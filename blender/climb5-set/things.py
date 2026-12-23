"""Things of a mountain camp, each round its own (0, 0, 0) on the ground, looking at the lens (-y): tents, mats, coils, packs, table with map, fire, logs, crate, lantern, helmet, little tree, flag, garland"""
from set_lib import *


def tent(main='orange', low='cream', w=.78, dp=.66, h=1.0, door=True, seed=0, snow=False):
    """a dome tent: two crossing poles, the cloth sags between them; arched door with a rolled flap, a dark skirt, pegs and lines"""
    A, R = 24, 7

    def at(a, t, out=0.0):
        """a = the angle (door at -90 degrees), t = 0 ground .. 1 top"""
        c, s = math.cos(a), math.sin(a)
        e = 2 / 3.6
        x, y = w * math.copysign(abs(c) ** e, c), dp * math.copysign(abs(s) ** e, s)
        f = math.pi / 2 * t
        pole = abs(math.cos(2 * a)) ** 1.0                    # 0 on the poles (45, 135 ...), 1 between them
        k = math.cos(f) ** .72 * (1 - .085 * math.sin(2 * f) * pole)
        z = h * math.sin(f) * (1 - .05 * pole * math.sin(2 * f))
        p = V3((x * k, y * k, z))
        n = V3((x / w ** 1.6, y / dp ** 1.6, .02 + 1.15 * math.sin(f)))
        return p + n.normalized() * out
    g = Geo()
    T_ = [0, .10, .24, .42, .60, .77, .90]
    rows = []
    for t in T_:
        row = []
        for i in range(A):
            a = math.tau * (i + .5) / A
            p = at(a, t)
            e = .02
            n = (at(a + e, t) - at(a - e, t)).cross(at(a, min(1, t + e)) - at(a, max(0, t - e)))
            row.append(g.v(p, n if n.dot(p) > 0 else -n))
        rows.append(row)
    for p, q in zip(rows, rows[1:]):
        g.strip(p, q)
    top = g.v(at(0, 1) + V3((0, 0, .004)), (0, 0, 1))
    g.fan(top, rows[-1])

    def look(p, n, hh, d):
        t = p.z / h
        a = math.atan2(p.y / dp, p.x / w)
        return (main, .40 + .30 * t + .22 * n.z + .10 * abs(math.sin(2 * a)), d)
    for i in cut_z(g, .115 * h, .004):                        # the skirt on the ground: dark, with a clean line (cream faded into the cloth and looked unpainted in the shade)
        g.M[i] = ('ink', None, None, 1.0, 1.0, None, lambda p, n, hh, d: ('ink', .40 + .25 * n.z + 1.2 * p.z / h, d))
    g.look(main, fn=look)
    for k in (0, 1):                                          # the poles in their sleeves
        P = [at(math.pi / 4 + k * math.pi / 2, t, .010) for t in (0, .12, .28, .46, .64, .82, 1)]
        P += [at(math.pi / 4 + k * math.pi / 2 + math.pi, t, .010) for t in (.82, .64, .46, .28, .12, 0)]
        g.add(tube(P, .0130, 5, False).look('ink', fn=lambda p, n, hh, d: ('ink', .6 + .3 * n.z, d)))
    if door:
        def on(u, v, out):                                    # u -1..1 across the door, v 0..1 up
            return at(-math.pi / 2 + u * .52, .02 + v * .66, out)
        N_ = 12
        O = [(-1, 0)] + [(-math.cos(math.pi * i / N_) * 1.0, .45 + .55 * math.sin(math.pi * i / N_)) for i in range(N_ + 1)] + [(1, 0)]
        inn = Geo()
        U = lambda v: .97 * (1 if v < .45 else math.sqrt(max(0, 1 - ((v - .45) / .55) ** 2)))
        rows = []
        for v in (0, .2, .45, .62, .77, .88, .95, .99):
            rows.append([inn.v(on(u * U(v), v * .985, .013), at(-math.pi / 2, .02 + v * .66) - V3((0, 0, .2))) for u in (-1, -.5, 0, .5, 1)])
        for a, b in zip(rows, rows[1:]):
            inn.strip(a, b, False)
        g.add(inn.look('ink', fn=lambda p, n, hh, d: ('ink', .05 + .55 * max(0, .5 - p.z), 0)))
        g.add(tube([on(u, v, .016) for u, v in O], .0150, 6).look(low, fn=lambda p, n, hh, d: (low, .7 + .2 * n.z, d)))
        P = [on(-1.18 - .10 * math.sin(v * 3), v, .030) for v in (.06, .22, .4, .58, .74)]
        g.add(tube(P, [.026, .034, .032, .034, .022], 7).look(low, fn=lambda p, n, hh, d: (low, .55 + .25 * n.z, d)))
        for v in (.25, .58):
            q = on(-1.18 - .10 * math.sin(v * 3), v, .030)
            g.add(ring_of(.036, .036, .006, 8, 4).move(rot=(90, 0, 0)).move(loc=q).look('ink', h=.6))
    for i, a in enumerate((math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)):      # lines and pegs
        p = at(a, .52, .012)
        q = at(a, 0) * 1.0
        d = V3((q.x, q.y, 0)).normalized()
        e = V3((q.x, q.y, 0)) + d * (.20 if a < math.pi else .13)
        g.add(tube([p, e + V3((0, 0, .02))], .0055, 4, False).look('cream', h=.8, ao=.3))
        g.add(tube([e + V3((0, 0, -.03)) - d * .008, e + V3((0, 0, .055)) + d * .012], .010, 5).look('metal', h=.7, ao=.4))
    return g


def mat(col, w=1.18, d=1.02, h=.15):
    """a crash mat: two soft halves on a dark base, a light seam, two handles in front"""
    g = Geo()
    for s in (-1, 1):
        g.add(rbox(w / 2 - .014, d - .012, h * .62, .030, 1, skip='b', z0=0).move(loc=(s * (w / 4 + .001), 0, 0)).look('ink', fn=lambda p, n, hh, dd: ('ink', .42 + .25 * n.z, dd)))
        g.add(rbox(w / 2 - .008, d, h * .52, .030, 2, skip='b', z0=h * .50).move(loc=(s * (w / 4 + .001), 0, 0)).look(col, fn=lambda p, n, hh, dd: (col, .52 + .25 * n.z, dd)))
        g.add(rbox(w / 2 - .20, .055, .010, .004, 1, skip='b', z0=h * 1.02 - .003).move(loc=(s * (w / 4 + .001), -d / 2 + .16, 0)).look('cream', h=.75, ao=.4))
        g.add(tube(smooth_path([(s * w / 4 - .085, -d / 2 + .004, h * .55), (s * w / 4 - .055, -d / 2 - .030, h * .50), (s * w / 4 + .055, -d / 2 - .030, h * .50), (s * w / 4 + .085, -d / 2 + .004, h * .55)], 2), .010, 5).look('cream', h=.7, ao=.6))
    return g


def coil(ramp='rope', R=.185, turns=4, r=.0145, seed=0):
    """a rope laid in rings, held together by three turns round the bundle, its end free"""
    rnd, P, n = random.Random(seed), [], 12
    off = [(rnd.uniform(-.014, .014), rnd.uniform(-.014, .014), rnd.uniform(-.012, .020)) for _ in range(turns + 1)]
    for i in range(turns * n + 1):
        k, f = divmod(i / n, 1)
        k = int(min(k, turns - 1))
        a, b = off[k], off[k + 1]
        ox, oy, dr = (a[j] + (b[j] - a[j]) * f for j in range(3))
        t = math.tau * i / n + .6
        q = (R + dr) * (1 + .04 * math.sin(2 * t + k))
        P.append((ox + q * math.cos(t), oy + q * .88 * math.sin(t), r + (i / n) * r * 1.55))
    e = V3(P[-1])
    P += [tuple(e + V3(v)) for v in ((-.05, .08, -.03), (-.13, .12, -.065), (-.22, .10, -.075))]
    P[-1] = (P[-1][0], P[-1][1], r), 
    P[-1] = P[-1][0]
    P[-2] = (P[-2][0], P[-2][1], max(r, P[-2][2]))
    g = rope(P, r, ramp, 5, .075)
    H = turns * r * 1.55 + r * 2
    for j in range(3):                                        # the turns that hold it
        a = -.45 + j * .085
        c = V3((R * math.cos(a), R * .88 * math.sin(a), H / 2))
        u = V3((math.cos(a), .88 * math.sin(a), 0)).normalized()
        L = [c + u * (.036 * math.cos(t)) + V3((0, 0, (H / 2 + .008) * math.sin(t))) for t in (math.tau * i / 10 for i in range(8))]
        g.add(rope_loop(L, r * .92, ramp))
    return g


def rope_loop(L, r, ramp):
    return loop(L, r, 5).look(ramp, fn=lambda p, n, h, d: (ramp, .45 + .3 * n.z, d * .8))


def pack(main='teal', flap='orange', roll='yellow'):
    """a rucksack standing on the ground, its pockets to the lens; a mat rolled on top; 0.62 m high"""
    def f(x, y, z):
        w = .160 + .012 * np.sin(np.clip(z / .5, 0, 1) * 3.1)
        d = box3(x / (w / .165), y - .010 * np.cos(z * 6), z - .235, .165, .105, .235, .060)
        return smin(d, box3(x, y + .110, z - .165, .105, .045, .115, .040), .012)
    g = vol(f, (-.21, -.19, -.02), (.21, .15, .50), .0115, 300, blur=1)
    lid = rbox(.335, .255, .110, .048, 1, z0=.420)
    g.look(main, fn=lambda p, n, h, d: (main, .36 + .75 * p.z + .15 * n.z, d))
    g.add(lid.move(loc=(0, -.006, 0)).look(flap, fn=lambda p, n, h, d: (flap, .5 + .25 * n.z, d)))
    for s in (-1, 1):
        g.add(rbox(.070, .125, .190, .030, 1, z0=.035).move(loc=(s * .185, .0, 0)).look(flap, fn=lambda p, n, h, d: (flap, .35 + .8 * p.z + .1 * n.z, d)))
        g.add(rbox(.022, .012, .235, .004, 1, z0=.245).move(loc=(s * .078, -.134, -.02)).lean(-8 if False else 0, 'y').look('ink', h=.55))
        g.add(rbox(.034, .016, .024, .004, 1, z0=.345).move(loc=(s * .078, -.139, 0)).look('metal', h=.7))
        g.add(tube(smooth_path([(s * .085, .100, .40), (s * .100, .150, .36), (s * .105, .155, .20), (s * .110, .105, .07)], 3), .017, 6).look('ink', fn=lambda p, n, h, d: ('ink', .6 + .2 * n.z, d)))
    b = lathe([(0, -.215), (.050, -.215), (.062, -.205), (.062, .205), (.050, .215), (0, .215)], 12).move(rot=(0, 90, 0)).move(loc=(0, .010, .585))
    g.add(b.look(roll, fn=lambda p, n, h, d: ('cream', .6, d) if abs(n.x) > .8 and math.hypot(p.y - .01, p.z - .585) < .045 else (roll, .55 + .28 * n.z, d)))
    for s in (-1, 1):
        g.add(ring_of(.069, .069, .009, 12, 4, 1.4).move(rot=(0, 0, 90)).move(loc=(s * .11, .010, .585)).look('ink', h=.6, ao=.5))
    g.add(tube(smooth_path([(-.035, .02, .642), (-.025, .02, .675), (.025, .02, .675), (.035, .02, .642)], 2), .009, 5).look('ink', h=.7))
    return g


def camptable(w=1.10, d=.62, h=.50):
    """slats on crossed legs"""
    g = Geo()
    for i in range(5):
        g.add(rbox(w, d / 5 - .012, .030, .010, 1, z0=h - .030).move(loc=(0, (i - 2) * d / 5, 0)).look('plank', fn=lambda p, n, hh, dd, i=i: ('plank', .50 + .05 * (i % 2) + .2 * n.z + .08 * float(noise(p.x * 3 + i * 5)), dd)))
    for s in (-1, 1):
        for q in (-1, 1):
            g.add(tube([(s * (w / 2 - .10) + q * .014, q * (d / 2 - .02), 0), (s * (w / 2 - .10) + q * .014, -q * (d / 2 - .05), h - .03)], .017, 6).look('board', fn=grad('board', 0, h, .35, .7)))
        g.add(rbox(.035, d - .06, .028, .008, 1, z0=h - .058).move(loc=(s * (w / 2 - .10), 0, 0)).look('board', h=.5))
    g.add(tube([(-w / 2 + .10, 0, h * .49), (w / 2 - .10, 0, h * .49)], .013, 6).look('board', h=.5))
    return g


def trailmap(z, w=.62, d=.44):
    """the map: hills in soft colours, a lake, a red way up to a cross; its corners curl, no words"""
    nx, ny = 14, 10
    g = Geo()
    hill = lambda x, y: float(noise(x * 3.1 + 4, y * 3.1, 0, 4)) * .6 + .9 * math.exp(-((x - .16) ** 2 + (y - .08) ** 2) / .018)
    curl = lambda x, y: .004 + .045 * max(0, (abs(x) / (w / 2) + abs(y) / (d / 2) - 1.50) / .5) ** 2 + .003 * math.sin(x * 9)

    def cell(x, y, k):
        e = .01
        n = V3(((curl(x - e, y) - curl(x + e, y)), (curl(x, y - e) - curl(x, y + e)), 2 * e)) * k
        return g.v((x, y, z + curl(x, y) + (.0 if k > 0 else -.0005)), n)
    for k in (1, -1):
        R = [[cell((i / nx - .5) * w, (j / ny - .5) * d, k) for i in range(nx + 1)] for j in range(ny + 1)] if k > 0 else [[cell((i / 7 - .5) * w, (j / 5 - .5) * d, k) for i in range(8)] for j in range(6)]
        for a, b in zip(R, R[1:]):
            g.strip(a, b, False)

    def look(p, n, h, dd):
        x, y = p.x, p.y
        if n.z < 0:
            return ('cream', .4, dd)
        if abs(x) > w / 2 - .035 or abs(y) > d / 2 - .035:
            return ('cream', .85, dd * .5)
        v = hill(x, y)
        if v < -.18:
            return ('blue', .75, dd * .5)
        return (('green' if v < .22 else 'plank' if v < .60 else 'white'), .62 + .25 * (v % .22) / .22, dd * .5)
    g.look('cream', fn=look)
    W = smooth_path([(-.20, -.13, 0), (-.12, -.05, 0), (-.03, -.08, 0), (.04, .0, 0), (.10, .02, 0), (.155, .075, 0)], 3)
    g.add(tube([(p.x, p.y, z + curl(p.x, p.y) + .003) for p in W], .0050, 4).look('red', h=.6, ao=0))
    for s in (-1, 1):
        c = V3((.160, .082, z + curl(.16, .08) + .004))
        g.add(tube([c + V3((-.020, -.020 * s, 0)), c + V3((.020, .020 * s, 0))], .0060, 4).look('red', h=.65, ao=0))
    return g


def mug(col):
    g = lathe([(0, 0), (.030, 0), (.034, .006), (.035, .070), (.037, .076), (.031, .076), (.030, .050), (0, .050)], 12).look(col, fn=lambda p, n, h, d: ('board', .3, 0) if math.hypot(p.x, p.y) < .0305 and .045 < p.z < .06 and n.z > .5 else (col, .5 + 3 * p.z * .8, d))
    g.add(tube(smooth_path([(.034, 0, .060), (.056, 0, .056), (.056, 0, .026), (.034, 0, .020)], 2), .0055, 5, False).look(col, h=.6))
    return g


def flask(col='teal'):
    g = lathe([(0, 0), (.036, 0), (.041, .008), (.041, .185), (.033, .205)], 12).look(col, fn=lambda p, n, h, d: ('cream' if .120 < p.z < .150 else col, .45 + 2 * p.z, d))
    return g.add(lathe([(.034, .200), (.036, .208), (.036, .245), (.028, .256), (0, .258)], 12).look('metal', fn=lambda p, n, h, d: ('metal', .45 + .4 * n.z, d)))


def lantern():
    g = lathe([(0, 0), (.050, 0), (.055, .008), (.055, .026), (.042, .034)], 12).look('red', fn=grad('red', 0, .04, .4, .8))
    g.add(lathe([(.036, .032), (.044, .055), (.044, .095), (.034, .120)], 12).look('flamey', h=.55, ao=0, mat='M_ToyGlow'))
    g.add(lathe([(.044, .116), (.050, .124), (.034, .148), (.012, .160), (0, .162)], 12).look('red', fn=grad('red', .11, .16, .4, .9)))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        g.add(tube([(.050 * math.cos(a), .050 * math.sin(a), .022), (.050 * math.cos(a), .050 * math.sin(a), .124)], .0045, 4, False).look('red', h=.5, ao=.3))
    return g.add(tube(smooth_path([(-.040, 0, .135), (-.036, 0, .205), (0, 0, .225), (.036, 0, .205), (.040, 0, .135)], 2), .0045, 4).look('metal', h=.7, ao=0))


def rock(a, b, c, seed, tris=60, ramp='stone', sink=.25):
    R = random.Random(seed)
    A = []
    for _ in range(9):
        v = V3((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        A.append((*v, R.uniform(.72, .88)))

    def f(x, y, z):
        x, y, z = x / a, y / b, (z - c * (1 - 2 * sink) * .5) / (c * .5 / (1 - sink) * 1.0)
        return np.maximum(np.sqrt(x * x + y * y + z * z) - 1, np.maximum.reduce([p * x + q * y + s * z - o for p, q, s, o in A])) * min(a, b, c / 2)
    return vol(f, (-a - .02, -b - .02, -.03), (a + .02, b + .02, c + .03), max(a, b) / 11, tris, blur=1, drop=lambda P: P[:, 2] < -.012).look(ramp, fn=lambda p, n, h, d: (ramp, .5 + .4 * n.z, d))


def fire():
    """stones in a ring, burnt logs leaning together; the flames are a piece of their own"""
    g, R = Geo(), random.Random(2)
    for i in range(9):
        a = math.tau * i / 9
        s = R.uniform(.85, 1.15)
        g.add(rock(.066 * s, .056 * s, .085 * s, i, 46).move(rot=(0, 0, math.degrees(a) + 90)).move(loc=(.235 * math.cos(a), .235 * math.sin(a), 0)))
    e = lathe([(.185, .004), (.10, .022), (0, .030)], 12)
    g.add(e.look('char', fn=lambda p, n, h, d: ('char', .3, 0)))
    for i in range(5):
        a = math.tau * i / 5 + .3
        q, t = V3((.165 * math.cos(a), .165 * math.sin(a), .022)), V3((-.028 * math.cos(a + .5), -.028 * math.sin(a + .5), .235 + .02 * (i % 2)))
        g.add(tube([q, q.lerp(t, .5), t], [.027, .025, .020], 7).look('board', fn=lambda p, n, h, d: ('char' if p.z > .15 else 'board', .4 + .2 * n.z, d)))
    return g


def flames():
    """three soft tongues, no light on them; the game lets them flicker (its foot is the point it stretches from)"""
    g = Geo()
    for x, y, h, r, tw in ((0, 0, .36, .085, 1), (.060, -.040, .24, .055, -1.3), (-.062, -.030, .27, .058, .8)):
        for k, (nm, s, dz) in enumerate((('flameo', 1, 0), ('flamey', .60, -.0))):
            H, n = h * (1 if k == 0 else .62), 8
            f = lathe([(0, 0), (r * s * .72, H * .05), (r * s, H * .22), (r * s * .84, H * .42), (r * s * .50, H * .66), (r * s * .22, H * .86), (0, H)], n)
            f.deform(lambda p, h=h, tw=tw: (p.x + .035 * tw * math.sin(p.z / h * 3.6), p.y + .02 * math.cos(p.z / h * 4 * tw), p.z))
            if k:
                f.move(loc=(0, -r * .62, .012))
            f.look(nm, fn=lambda p, n, hh, d, nm=nm, H=H: (nm, .95 - .75 * p.z / H, 0), mat='M_ToyGlow')
            g.add(f.move(loc=(x, y, .025)))
    return g


def log(L=.62, r=.085):
    """a log to sit on"""
    n = 11
    P = [(0, -L / 2), (r * .80, -L / 2), (r * .97, -L / 2 + .014), (r, -L / 6), (r * .98, L / 6), (r * .97, L / 2 - .014), (r * .80, L / 2), (0, L / 2)]
    g = lathe(P, n).move(rot=(0, 90, 0))
    g.deform(lambda p: (p.x, p.y, p.z * (1 + .05 * math.sin(p.x * 9)) + r * .92))
    return g.look('board', fn=lambda p, nn, h, d: ('plank', .75 - 2.5 * abs(math.hypot(p.y, p.z - r * .92) - r * .4), d) if abs(nn.x) > .75 else ('board', .42 + .3 * nn.z + .12 * float(noise(p.x * 5, p.y * 20, p.z * 20)), d))


def helmet(col):
    def f(x, y, z):
        d = ell(x, y, z - .015, .105, .128, .118)
        d = np.maximum(d, -(z - .012 - .10 * np.clip(-y - .05, 0, 1)))
        return smax(d, -ell(x, y, z - .0, .086, .108, .098), .006)
    g = vol(f, (-.13, -.16, -.02), (.13, .16, .16), .0075, 380, blur=1)
    g.look(col, fn=lambda p, n, h, d: ('ink' if n.dot(V3((p.x, p.y, p.z))) < 0 else 'white' if abs(p.x) < .020 else col, .48 + .35 * n.z, d))
    for s in (-1, 1):
        for y in (-.045, .015):
            g.add(rbox(.030, .050, .012, .005, 1, z0=0).move(rot=(0, 0, 0)).move(loc=(s * .052, y, .112)).look('ink', h=.5))
    return g


def crate():
    """a crate of holds: planks, and holds in four colours looking out"""
    g = Geo()
    W, D, H = .42, .30, .22
    for z in (.02, .115):
        for s in (-1, 1):
            g.add(rbox(W, .018, .085, .006, 1, z0=z).move(loc=(0, s * D / 2, 0)).look('plank', fn=lambda p, n, h, d, z=z: ('plank', .46 + .3 * n.z + z * .8, d)))
            g.add(rbox(.018, D - .02, .085, .006, 1, z0=z).move(loc=(s * (W / 2 - .010), 0, 0)).look('plank', fn=lambda p, n, h, d, z=z: ('plank', .42 + .3 * n.z + z * .8, d)))
    for s in (-1, 1):
        for q in (-1, 1):
            g.add(rbox(.030, .030, H, .006, 1, z0=0).move(loc=(s * (W / 2 - .030), q * (D / 2 - .024), 0)).look('board', h=.5))
    g.add(rbox(W - .03, D - .03, .02, .004, 1, z0=.10).look('ink', h=.2))
    R = random.Random(9)
    for i, c in enumerate(('orange', 'blue', 'yellow', 'purple', 'orange', 'blue', 'yellow')):
        x, y = (-.13, -.045, .045, .13, -.09, .0, .09)[i], (-.06 if i < 4 else .055)
        s = R.uniform(.9, 1.1)
        b = rock(.060 * s, .050 * s, .105 * s, 30 + i, 60, c, .1).move(rot=(0, 0, R.uniform(0, 360))).move(loc=(x, y, .135 + R.uniform(0, .02)))
        g.add(b)
    return g


def tree(H=1.25, seed=1, lights=True, snow=0.0):
    """a small pine with baubles, a chain of lights and a star"""
    g = tube([(0, 0, -.05), (0, 0, H * .3)], .040, 7, False).look('board', h=.35)
    n, tiers = 12, 4
    for k in range(tiers):
        z0, r = H * (.14 + .19 * k), H * (.30 - .062 * k)
        z1 = z0 + H * (.34 - .025 * k)
        prof = [(r * .30, z0 + .05 * H), (r * .96, z0), (r, z0 + .012), (r * .62, z0 + (z1 - z0) * .36), (r * .27, z0 + (z1 - z0) * .72), (0, z1)]
        c = lathe(prof, n)
        c.deform(lambda p, r=r, k=k: (p.x * (1 + .10 * math.cos(math.atan2(p.y, p.x) * 6 + k)), p.y * (1 + .10 * math.cos(math.atan2(p.y, p.x) * 6 + k)), p.z - .045 * H * (math.hypot(p.x, p.y) / r) ** 2 * (.6 + .4 * math.cos(math.atan2(p.y, p.x) * 6 + k))))
        c.look('pine', fn=lambda p, nn, h, d, z0=z0, z1=z1: (('snow', .7, d) if snow and nn.z > .3 and float(noise(p.x * 8, p.y * 8, p.z * 8)) > .5 - snow else ('pine', .28 + .55 * (p.z - z0) / (z1 - z0) + .15 * nn.z, d)))
        g.add(c)
    if lights:
        R = random.Random(seed)
        bark = BVHTree.FromPolygons([tuple(p) for p in g.V], g.F)

        def skin(a, z, out):                                  # on the branches, not beside them
            e = V3((math.cos(a), math.sin(a), 0))
            q = bark.ray_cast(e * H + V3((0, 0, z)), -e)
            return q[0] + e * out
        for i in range(30):                                   # the lights wind round it
            z = H * (.16 + .72 * i / 30)
            a = i * .92
            c = ('flamey', 'magenta', 'gold', 'teal')[i % 4]
            g.add(lathe([(0, -.014), (.013, 0), (0, .016)], 5).move(loc=skin(a, z, .004)).look(c, h=.75, ao=0, mat='M_ToyGlow'))
        for i in range(11):
            z = H * (.18 + .60 * i / 11)
            a = i * 2.4 + 1
            c = ('red', 'gold', 'blue')[i % 3]
            g.add(lathe([(0, -.030), (.021, -.021), (.030, 0), (.021, .021), (0, .030)], 8).move(loc=skin(a, z, .012)).look(c, fn=lambda p, nn, h, d, c=c: (c, .55 + .4 * nn.z, d * .5), mat='M_ToyShiny'))
        P = [(math.cos(math.pi / 2 + math.pi * i / 5) * (.085 if i % 2 == 0 else .038), math.sin(math.pi / 2 + math.pi * i / 5) * (.085 if i % 2 == 0 else .038)) for i in range(10)]
        s = extrude(round_outline(P, .006, 1), .034, .010, True).move(loc=(0, -.017, H * .975 + .020))
        g.add(s.look('gold', h=.7, ao=0, mat='M_ToyGlow'))
    return g


def garland(a, b, sag=.22, cols=('red', 'cream', 'teal', 'yellow'), n=9, flat=False):
    """a line with plain little cloths between two points"""
    a, b = V3(a), V3(b)
    f = lambda t: a.lerp(b, t) - V3((0, 0, sag * 4 * t * (1 - t)))
    g = tube([f(i / 14) for i in range(15)], .0055, 4, False).look('cream', h=.6, ao=.2)
    for i in range(n):
        t0, t1 = (i + .22) / n, (i + .80) / n
        p, q = f(t0), f(t1)
        d = (q - p).length
        m = (p + q) / 2 - V3((0, .012 * (1 if i % 2 else -1), d * 1.05))
        nn = (q - p).cross(m - p)
        if nn.y > 0:
            nn = -nn
        c = Geo()
        A = [c.v(v, nn) for v in (p, q, m)]
        c.tri(*A)
        g.add(c.look(cols[i % len(cols)], fn=lambda pt, n_, h, dd, c=cols[i % len(cols)]: (c, .62, dd * .4), mat='M_ToyLeaf'))
    return g


def pole(h, r=.022, ball=True):
    g = tube([(0, 0, -.06), (0, 0, h * .5), (0, 0, h)], [r * 1.15, r, r * .85], 7).look('plank', fn=grad('plank', 0, h, .3, .85))
    if ball:
        g.add(lathe([(0, -.012), (.030, .006), (.036, .030), (.026, .052), (0, .060)], 9).move(loc=(0, 0, h)).look('orange', fn=lambda p, n, hh, d: ('orange', .55 + .3 * n.z, 0)))
    return g
