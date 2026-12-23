"""THE SUMMIT, y = 0 is 70 m, right behind the upper edge of Blender F's frozen wall (his snow ends at d -0.75). Places as at the base camp: x = his X, d = out of the wall, here all negative = inland.
Seen three ways: from 4 m in front of him, straight in (d falls): podium, deck, the last horn with the flag, the sun behind it; from behind the podium out over the edge (d rises); from below while he climbs.
The snow field is flat (y 0) where they walk (routes +-0.6 to d -2.6) and under the podium (d -3). Free for the podium's lens: |x| < 1.8 above 0.5 m from d -12.5 to -4."""
from things import *
from toy_lib import geodesic
from folk import FOLK, man
from rock import Block as B, Stone, Wall, shade
from dress import rock_mesh, cushion_mesh, game, soft
from vol import hexl, noise as N3
import set_lib

WORLD = True
INFO, COUNT = {}, []
LOW = False                                                    # set_kit.py: summit-low


def pick(high, low):
    return low if LOW else high


ICE = {k: hexl(v) for k, v in dict(stone="#7f8db4", shade="#5a64a4", light="#d2def2", grass="#eaf1fb", grass_d="#a9c2ea", grass_l="#ffffff").items()}
LANES = (1.7, -1.7, 4.65, -4.65)
SUN = V3((-.35, .52, -.78)).normalized()                       # X, y, d: from behind the horn
CLOUD = -9.0


CREST = (1.30, -14.6, 3.05)                                    # x, d, height of the very top: the flag stands here


def field(x, d):
    """the height of the snow"""
    z = .045 * N3(x / 3.4, d / 2.6, 0 * x, 5) + .13 * N3(x / 6.5 + 3, d / 5.2, 0 * x, 8)
    calm = np.maximum(sst(-3.9, -2.9, d) * sst(3.4, 2.4, np.abs(x) - 0.0), 0)                 # the podium's place
    for L in LANES:
        calm = np.maximum(calm, sst(1.05, .6, np.abs(x - L)) * sst(-3.4, -2.7, d))
    z = z * (1 - calm)
    lip = sst(-1.7, -.9, d) * .30
    for L in LANES:
        lip = lip * (1 - sst(1.0, .55, np.abs(x - L)))
    u, v = x - CREST[0], d - CREST[1]
    q = np.sqrt(((u + .35 * v) / np.where(u + .35 * v < 0, 2.15, 1.45)) ** 2 + (v / np.where(v > 0, 1.12, .8)) ** 2 + .07) * (1 + .13 * N3(np.arctan2(v, u) * 1.9, 0 * x, 0 * x + 2, 6))
    ridge = np.sqrt(((x - CREST[0]) / 5.5) ** 2 + (d - CREST[1]) ** 2 + .3)
    crest = smax(smax(CREST[2] - .74 * q, CREST[2] * .62 - .52 * ridge, .35), 0 * x, .6) - .15
    crest = np.maximum(crest, 0) * sst(-6.5, -9.0, d)
    return z + lip + crest + .5 * sst(5.0, 7.5, np.abs(x)) * sst(-2.5, -5.5, d) * sst(-13, -9, d)


def rim(x, d):
    """how far outside of the field: its outline from above, a little uneven"""
    w = 8.5 + .24 * (d + .3) + .35 * N3(d / 2.1, x * 0, x * 0 + np.sign(x), 4)
    return smax((np.abs(x) - w) * .97, smax(d + .42, -17.2 - d, .3), .5)


def mountain():
    W = Wall((-10.4, -5.2, -18.4), (10.4, 6.4, .3), .115)
    S = dict(e=.17, fac=.16, nf=2, back=-20, st=0.0)
    W.add(B(-8.7, 8.7, -7, -.95, -.50, sl=-.24, sr=-.24, sb=.1, st=0.0, e=.25, fac=0, back=-20),
          B(-9.9, -7.3, -7, -1.35, -1.3, sl=-.26, sb=.2, tx=.10, cut=dict(tl=1.0), **S), B(-8.9, -6.3, -7, -.75, -5.2, sl=-.25, tx=.12, cut=dict(tl=.8), **S), B(-7.9, -5.2, -7, .15, -9.6, sl=-.2, cut=dict(tl=1.1), **S),
          B(7.4, 9.9, -7, -1.05, -1.6, sr=-.26, sb=.2, tx=-.10, cut=dict(tr=1.0), **S), B(6.6, 9.0, -7, -1.6, -5.6, sr=-.25, tx=-.12, cut=dict(tr=.9), **S), B(5.4, 7.9, -7, .35, -10.6, sr=-.2, cut=dict(tr=1.2), **S), k=.10)
    # boulders that break out of the flanks of the top
    for x, d, r, s, up in ((-.75, -11.75, .95, 21, .30), (.25, -12.75, .62, 24, .34), (3.75, -12.0, .86, 27, .26), (2.75, -13.05, .55, 22, .30), (-2.75, -12.9, .80, 29, .22), (5.0, -13.3, .7, 31, .15), (-4.6, -13.4, .9, 33, .2)):
        W.add(Stone(x, float(field(np.array([x]), np.array([d]))[0]) + r * (up - .25), d, r * 1.15, r * 1.05, r * .9, s, e=.10), k=.05)
    # a few stones that look out of the snow
    for x, d, r, s in ((-5.6, -4.4, .62, 3), (-6.5, -7.8, .8, 5), (-3.3, -10.9, .60, 11), (6.9, -4.2, .7, 14), (3.9, -11.2, .42, 2)):
        W.add(Stone(x, float(field(np.array([x]), np.array([d]))[0]) + r * .02, d, r * 1.2, r * .8, r, s, e=.12), k=.05)
    W.soften(.035, 1.6, 3)
    X, Y, Z = np.meshgrid(*W.ax, indexing='ij', sparse=True)
    G = W.cushion(.36, .14, lambda x, y, d: np.minimum(.5, .35 - .8 * (d + .9)), puff=.06)
    h, r = field(X, Z), rim(X, Z)
    f = smax(smax(Y - h, r + .02, .26), -1.05 - Y, .1)
    G.D = -smax(-G.D, -f, .12)
    G.blur(1)
    hid = lambda P: (P[:, 2] < -17.6) | (P[:, 1] < -4.7)
    a = rock_mesh(W, pick(2300, 1300), hid, pal=ICE)
    b = cushion_mesh(W, G, pick(3600, 2200), hid, pal=ICE)
    V, F = [], []
    for P, _, _, _, I in (a, b):
        F += (I + len(V)).tolist()
        V += [(x, -d, y) for x, y, d in P.tolist()]
    set_lib._gt['summit'] = BVHTree.FromPolygons(V, F)
    print('KIT summit rock', len(a[4]), 'snow', len(b[4]))
    out = {}
    for m, (P, N, C, O, I) in (('M_ToyStone', a), ('M_ToySnow', b)):
        k = P[I].mean(1)[:, 2]
        for name, s in (('Top', k > -11.5), ('Horn', k <= -11.5)):
            u, i = np.unique(I[s], return_inverse=True)
            out.setdefault(name, []).append((m, (game(P[u]), game(N[u]), np.concatenate([C, O[:, None]], 1)[u], i.reshape(-1, 3))))
    return out


def top(x, d, z=7.0):
    q = set_lib._gt['summit'].ray_cast(V3((x, -d, z)), V3((0, 0, -1)))
    return q[0].z if q[0] is not None else -99


def low(x, d, r=.12):
    H = sorted(top(x + a, d + b) for a in (-r, 0, r) for b in (-r, 0, r))
    return .35 * H[2] + .65 * H[4]


def put(g, x, d, a=0, r=.12, sink=.01, s=1.0):
    fix(g)
    if s != 1:
        g.move(scale=s)
    return g.move(rot=(0, 0, a)).move(loc=(x, -d, low(x, d, r) - sink))


# ------------------------------------------------------------------ the podium: four steps, 1.12 m from middle to middle, their fronts look inland (d -), where the lens is
STEPS = ((0.0, 1.0, 'gold', 'purple'), (1.12, .70, 'white', 'teal'), (-1.12, .45, 'orange', 'blue'), (-2.17, .30, 'cream', 'red'))


def medal(c, r, star, near=True):
    """a round sign; near = the side the podium's lens stands on; the other side comes 2.5 m close when he stands at the edge: as many corners, a simpler rim"""
    g = lathe([(r, 0), (r * .97, .034), (r * .87, .038), (r * .78, .022), (r * .66, .032), (0, .032)] if near else [(r, 0), (r * .95, .036), (r * .78, .024), (0, .028)], pick(24, 20)).look(c, fn=lambda p, n, h, d: (c, .58 + .22 * n.z + .14 * p.y / r, 0), mat='M_ToyFar')
    if star:
        P = [((r * (.52 if i % 2 == 0 else .23)) * math.sin(i * math.pi / 5), (r * (.52 if i % 2 == 0 else .23)) * math.cos(i * math.pi / 5)) for i in range(10)]
        g.add(extrude(round_outline(P[::-1], .012 if near else 0, 1), .020, .006).move(rot=(-90, 0, 0)).move(loc=(0, 0, .052 if near else .044)).look('white', h=.95, ao=0, mat='M_ToyFar'))
    return g


def podium():
    g = Geo()
    for i, (x, h, c, body) in enumerate(STEPS):
        w = 1.10
        b = rbox(w, 1.04, h + .10 - .085, .05, pick(2, 1), z0=-.10, skip='tb')
        g.add(b.look(body, fn=lambda p, n, hh, d, h=h, body=body: (body, .30 + .42 * max(0, p.z) / max(h, .3) + .12 * n.z, d * .8)).move(loc=(x, 3.0, 0)))
        g.add(rbox(w + .05, 1.10, .095, .036, pick(2, 1), z0=h - .095).move(loc=(x, 3.0, 0)).look('cream', fn=lambda p, n, hh, d: ('cream', .66 + .24 * n.z, d * .6)))
        g.add(rbox(w - .15, .90, .02, .008, 1, z0=h - .012).move(loc=(x, 3.0, 0)).look(c if i < 3 else 'red', fn=lambda p, n, hh, d, c=c if i < 3 else 'red': (c, .62 + .1 * n.z, d * .5)))
        if h > .2:                                             # a round sign on both sides, all four have one
            for s in (1, -1):
                r = min(.30, (h - .145) * .42)
                m = medal(c, r, i == 0, s > 0)
                g.add(fix(m).move(rot=(90, 0, 0) if s < 0 else (90, 0, 180)).move(loc=(x, 3.0 + s * .515, (h - .095) * .5 + .025)))
    fix(g)
    # snow against its feet and on the back corners
    def f(x, y, z):
        d = 9.0 + 0 * (x + y + z)
        for a, b, r, q in ((.55, 2.42, .34, .15), (-.62, 2.40, .30, .12), (1.72, 2.66, .26, .15), (-1.72, 2.42, .34, .11), (-2.76, 2.7, .30, .12), (1.70, 3.40, .30, .14), (.5, 3.60, .30, .13), (-.60, 3.62, .36, .14), (-1.75, 3.58, .30, .12), (-2.72, 3.36, .26, .1)):
            d = smin(d, ell(x - a, y - b, z + .05, r * 1.05, r * .72, q * 1.35 + .05), .07)
        return d
    g.add(vol(f, (-3.3, 1.9, -.12), (2.3, 4.1, .26), .034, pick(620, 420), blur=1).look('snow', fn=lambda p, n, h, d: ('snow', .62 + .3 * n.z, d * .7), mat='M_ToySnow'))
    return g


# ------------------------------------------------------------------ the viewing deck
def deck(w=3.0, dp=2.3, h=.42):
    """planks on posts, a rail on three sides, two steps, a bench and a pair of big binoculars; the front (y -) is open"""
    g = Geo()
    n = 11
    for i in range(n):
        u = -w / 2 + (i + .5) * w / n
        g.add(cub(w / n - .022, dp + .05 * math.sin(i * 2.3), .055, h - .055, 'b').move(rot=(0, 0, .25 * math.sin(i * 4.1))).move(loc=(u, 0, 0)).look('plank', fn=lambda p, n_, hh, d, i=i: ('plank', .52 + .13 * math.sin(i * 5.7) + .22 * n_.z, d * .8)))
    for y in (-dp / 2 + .16, dp / 2 - .16):
        g.add(cub(w + .06, .11, .13, h - .181, 'b').move(loc=(0, y, 0)).look('board', ao=.8))
    P = [(-w / 2 + .07, -dp / 2 + .10), (-w / 2 + .07, .0), (-w / 2 + .07, dp / 2 - .07), (-w / 6, dp / 2 - .07), (w / 6, dp / 2 - .07), (w / 2 - .07, dp / 2 - .07), (w / 2 - .07, 0), (w / 2 - .07, -dp / 2 + .10)]
    for x, y in P:
        g.add(cub(.105, .105, h + .98 + 1.4, -1.4, 'b').move(loc=(x, y, 0)).look('board', fn=lambda p, n_, hh, d: ('board', .35 + .3 * p.z + .15 * n_.z, d * .8)))
        g.add(lathe([(.070, -.022), (.086, .004), (.062, .042), (0, .060)], 8, .39).move(loc=(x, y, h + .985)).look('snow', fn=lambda p, n_, hh, d: ('snow', .7 + .25 * n_.z, d * .6), mat='M_ToySnow'))
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        L = math.hypot(x1 - x0, y1 - y0) - .09
        a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        g.add(cub(L, .062, .085, h + .80, '').move(rot=(0, 0, a)).move(loc=((x0 + x1) / 2, (y0 + y1) / 2, 0)).look('plank', fn=lambda p, n_, hh, d: ('plank', .5 + .3 * n_.z, d * .8)))
        for z in (.30, .56):
            g.add(tube([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h + z - .045 * math.sin(math.pi * t)) for t in (.04, .35, .65, .96)], .014, 4, False).look('rope', ao=.6))
    for k in (0, 1):                                           # steps
        g.add(cub(1.05, .30, .07, h - .20 - .15 * k, 'b').move(loc=(-.2, -dp / 2 - .17 - .27 * k, 0)).look('plank', fn=lambda p, n_, hh, d: ('plank', .5 + .3 * n_.z, d * .8)))
        for s in (-1, 1):
            g.add(cub(.07, .22, h - .15 * k + .15, -.35, 'tb').move(loc=(-.2 + s * .42, -dp / 2 - .17 - .27 * k, 0)).look('board', h=.4))
    b = Geo()                                                  # the bench along the left rail
    b.add(rbox(1.35, .34, .06, .018, 1, z0=.40).look('red', fn=lambda p, n_, hh, d: ('red', .5 + .3 * n_.z, d * .8)))
    for s in (-1, 1):
        b.add(cub(.07, .28, .41, 0, 'tb').move(loc=(s * .52, 0, 0)).look('board', h=.45))
    g.add(fix(b).move(rot=(0, 0, 90)).move(loc=(-w / 2 + .36, .12, h - .005)))
    t = Geo()                                                  # the binoculars on their post
    t.add(lathe([(.17, 0), (.16, .035), (.05, .08), (.045, .98), (.07, 1.0), (.07, 1.08)], 8).look('metal', fn=grad('metal', 0, 1, .25, .8), mat='M_ToyShiny'))
    q = Geo()
    q.add(rbox(.26, .17, .15, .045, 1, z0=-.075).look('teal', fn=lambda p, n_, hh, d: ('teal', .5 + .35 * n_.z, d * .6), mat='M_ToyShiny'))
    for s in (-1, 1):
        q.add(lathe([(.0, -.17), (.044, -.165), (.046, .10), (.068, .14), (.070, .26), (.054, .262), (0, .235)], 9).move(rot=(-90, 0, 0)).move(loc=(s * .066, .02, .0)).look('ink', fn=lambda p, n_, hh, d: ('ink', .45 + .4 * n_.z, d * .5), mat='M_ToyShiny'))
    t.add(q.move(rot=(-8, 0, 0)).move(loc=(0, 0, 1.13)))
    g.add(fix(t).move(rot=(0, 0, -14)).move(loc=(w / 2 - .62, dp / 2 - .42, h)))
    return g


def lights(P, sag, n, cols=('gold', 'red', 'teal', 'blue', 'magenta')):
    """a string with little round lamps (they glow)"""
    g, k = Geo(), 0
    for a, b in zip(P, P[1:]):
        c = [V3(a).lerp(V3(b), t) - V3((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, 6)]
        g.add(tube(c, .008, 3, False).look('ink', h=.4, ao=0))
        for i in range(n):
            t = (i + .5) / n
            p = V3(a).lerp(V3(b), t) - V3((0, 0, sag * 4 * t * (1 - t) + .045))
            col = cols[k % len(cols)]
            k += 1
            g.add(lathe([(0, -.042), (.036, -.010), (.026, .024), (0, .038)], pick(7, 5)).move(loc=p).look(col, h=.80, ao=0, mat='M_ToyGlow'))
    return g


# ------------------------------------------------------------------ the flag: plain cloth, its pole apart; the game's shader lets it wave (x runs away from the pole)
def flag(w=1.95, h=1.2, k=1.0, c='orange'):
    w, h = w * k, h * k
    g = Geo()
    nx, ny = pick(14, 10), pick(5, 3)
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            g.V.append(V3((u * w, 0, -v * h + .02 * u)))
            g.N.append(V3((0, -1, 0)))
            g.M.append(None)
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            g.F += [(a, a + nx + 2, a + 1), (a, a + nx + 1, a + nx + 2)]
    g.mat = ['M_ToyFlag'] * len(g.F)
    return g.look(c, fn=lambda p, n, hh, d: (c, .60 - .22 * (-p.z / h) + .10 * math.sin(p.x * 3), 0))


def flagpole(L=3.4):
    g = lathe([(.050, -.5), (.050, .02), (.040, .06), (.034, L - .1), (.045, L - .08), (.045, L - .03), (0, L + .005)], 8).look('white', fn=grad('white', 0, L, .35, .85))
    g.add(lathe([(0, -.085), (.050, -.068), (.082, -.02), (.085, .02), (.055, .064), (0, .085)], 10).move(loc=(0, 0, L + .075)).look('gold', fn=lambda p, n, h, d: ('gold', .5 + .4 * n.z, 0), mat='M_ToyShiny'))
    return g


# ------------------------------------------------------------------ far away, without light: the colour is painted here
def hx(h):
    return np.array(hexl(h), np.float32)


def raw(P, C, I, mat='M_ToyFar'):
    """points in X, y, d -> a piece of the file"""
    P, C = np.asarray(P, np.float32), np.asarray(C, np.float32)
    N = np.zeros_like(P)
    N[:, 1] = 1
    A = np.ones((len(P), 1), np.float32) if C.shape[1] == 3 else np.zeros((len(P), 0), np.float32)
    return (mat, (game(P), game(N), np.concatenate([C, A], 1), np.asarray(I, np.int64).reshape(-1, 3)))


def hazy(C, r, P, near=22, far=420, k=.74):
    """the air between: far things take the sky's colour, warm on the sun's side"""
    a = P[:, [0, 2]] / np.maximum(1e-6, np.linalg.norm(P[:, [0, 2]], axis=1, keepdims=True))
    s = np.clip(a @ np.array((.06, -.998)), 0, 1) ** 5
    air = hx('#dcecfb') * (1 - s[:, None]) + hx('#ffeccb') * s[:, None]
    t = (k * np.clip((r - near) / (far - near), 0, 1) ** .62)[:, None]
    return C * (1 - t) + air * t


def heads(sea):
    """round heads that rise out of the sea of clouds: balls that cut into each other -> (points, colours, faces, which quarter)"""
    rs, out = np.random.RandomState(5), []
    for i in range(18):
        a = (i + rs.uniform(-.3, .3)) / 18 * 2 * math.pi
        r = (24, 47, 33, 66)[i % 4] * rs.uniform(.92, 1.08)
        s = min(5.4, .085 * r + 1.0) * rs.uniform(.85, 1.15)
        t = np.array([-math.sin(a), 0, math.cos(a)])                                   # along the ring: the head is wider than high
        o = np.array([r * math.cos(a), 0, r * math.sin(a) - 5])
        ring = o[None] + s * np.array([(math.cos(b), 0, math.sin(b)) for b in np.arange(8) * math.pi / 4])
        o[1] = float(np.mean(sea(ring[:, 0], ring[:, 2]))) + .10 * s
        B = [(o, s, pick(3, 2))]
        w = 1 if i % 2 else -1                                                         # its high side: left, right, left ...
        for k, (u, h, q) in enumerate(((-.86, -.16, .80), (.90, -.10, .62), (-1.62, -.22, .56), (1.50, -.20, .44), (.62, .10, .74))):
            u = u * w
            B.append((o + t * u * s * rs.uniform(.92, 1.08) + np.array([0, h * s, 0]) + np.array([math.cos(a), 0, math.sin(a)]) * rs.uniform(-.35, .25) * s, q * s * rs.uniform(.9, 1.1), pick(3, 2) if q > .5 else 2))
        for j, (c, q, fr) in enumerate(B):
            V, F = geodesic(fr)
            V, F = np.array([tuple(v) for v in V]), np.array(F)
            P = c + V * q
            m = P[F].mean(1)
            lie = P[:, 1] - sea(P[:, 0], P[:, 2])                                      # how high over the sea
            keep = lie[F].max(1) > -.25
            for jj, (c2, q2, _) in enumerate(B):
                if jj != j:
                    keep &= np.linalg.norm(P[F] - c2, axis=2).max(1) > q2 * .99
            F = F[keep]
            l = np.clip(V @ np.array(SUN) * 1.15, -.2, 1)
            v = np.clip((lie + .3) / (1.25 * s), 0, 1)
            near = np.min([np.linalg.norm(P - c2, axis=1) - q2 for jj, (c2, q2, _) in enumerate(B) if jj != j], axis=0)
            C = hx('#8a9ee0')[None] * np.ones((len(P), 1))
            C = C + (hx('#b7c6f3') - C) * sst(.02, .45, v)[:, None]
            C = C + (hx('#fffdf8') - C) * (sst(.10, .72, l + .25 * V[:, 1]) * (.30 + .70 * sst(.10, .55, v)))[:, None]
            C = C + (hx('#a3b3ea') - C) * (.55 * sst(.16 * s, 0, near))[:, None]
            C = C + (hx('#aebff0') - C) * (.7 * sst(.12 * s, 0, lie))[:, None]
            C = hazy(C, np.hypot(P[:, 0], P[:, 2]), P)
            u, F = np.unique(F, return_inverse=True)
            F = F.reshape(-1, 3)
            w = np.cross(P[u][F][:, 1] - P[u][F][:, 0], P[u][F][:, 2] - P[u][F][:, 0])
            flip = (w * V[u][F].mean(1)).sum(1) < 0
            F[flip] = F[flip][:, ::-1]
            out.append((P[u], C[u], F, int(math.floor((math.degrees(math.atan2(o[0], -o[2])) + 45) / 90)) % 4))
    return out


def clouds():
    """a sea of round clouds all round, 9 m below: one sheet with every ball rounded in; seen from above only"""
    rs = np.random.RandomState(12)
    R = [13.5]
    while R[-1] < 620:
        R.append(R[-1] * (pick(1.085, 1.11) if R[-1] < 90 else pick(1.15, 1.22)))
    R, na = np.array(R), pick(112, 84)
    balls = []
    r = 15.0
    while r < 520:
        size = r * .165 + 1.7
        n = int(2 * math.pi * r / (size * 1.18))
        for i in range(n):
            a, q = (i + rs.uniform(-.34, .34)) / n * 2 * math.pi, r * rs.uniform(.92, 1.10)
            balls.append((q * math.cos(a), q * math.sin(a), size * rs.uniform(.60, 1.10), rs.uniform(.55, 1.0)))
        r *= 1.20
    for x, z, s, k in list(balls):                             # little ones ride on the big ones
        if math.hypot(x, z) < 75:
            for _ in range(3):
                a, q = rs.uniform(0, 6.28), rs.uniform(.35, .85) * s
                balls.append((x + q * math.cos(a), z + q * math.sin(a), s * rs.uniform(.34, .52), rs.uniform(1.0, 1.7) * k))
    BL = np.array(balls)
    th = np.arange(na) / na * 2 * math.pi
    rr = R[:, None] * (1 + .03 * np.sin(th * 7)[None] * (R[:, None] < 40))
    rr = np.broadcast_to(rr, (len(R), na))
    tt = np.broadcast_to(th[None] + (np.arange(len(R)) % 2)[:, None] * math.pi / na, rr.shape)
    x, z = rr * np.cos(tt), rr * np.sin(tt)

    def height(x, z):
        h = np.full(x.shape, 0.02)
        for bx, bz, s, k in BL:
            q = ((x - bx) ** 2 + (z - bz) ** 2) / (s * s)
            m = q < 1.3
            if m.any():
                h[m] += np.exp(((np.sqrt(np.maximum(0, 1 - q[m] * .77)) * 1.25 - .35) * s * k * .80 + .3 * s) / (.085 * s) - 3.5) if False else np.maximum(0, (np.sqrt(np.maximum(0, 1 - q[m] * .77)) * 1.5 - .5) * k + .35) ** 15 * s ** 15
        return h ** (1 / 15) - .40 * (.20 * np.hypot(x, z) + 1.7) * .86
    h = height(x, z)
    e = .02 * rr
    gx, gz = (height(x + e, z) - height(x - e, z)) / (2 * e), (height(x, z + e) - height(x, z - e)) / (2 * e)
    n = np.stack([-gx, np.ones_like(gx), -gz], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.clip(n @ np.array(SUN) * 1.15, -.2, 1)
    v = np.clip((h + .6) / (rr * .13 + 1.7), 0, 1)
    c = hx('#7288d2')[None, None] * np.ones(x.shape + (1,))
    c = c + (hx('#aebff0') - c) * sst(.05, .55, v)[..., None]
    c = c + (hx('#fffdf8') - c) * (sst(.36, .84, l) * (.25 + .75 * sst(.15, .65, v)))[..., None]
    flat = np.minimum(1, 5.2 / (.2 * rr + 1.7) / .8)                                          # far balls lie flatter: nothing of the sea reaches the horizon
    P = np.stack([x, h * flat * .95 + CLOUD - .012 * np.maximum(0, rr - 14) ** .9, z - 5], -1).reshape(-1, 3)
    C = hazy(c.reshape(-1, 3), rr.reshape(-1), P)
    out, I = [], []
    for i in range(len(R) - 1):
        for j in range(na):
            a, b, u, w = i * na + j, i * na + (j + 1) % na, (i + 1) * na + j, (i + 1) * na + (j + 1) % na
            T = [(a, b, u), (b, w, u)] if i % 2 == 0 else [(a, w, u), (a, b, w)]
            for t in T:
                p, q, s = P[list(t)]
                I.append(t if np.cross(q - p, s - p)[1] > 0 else (t[0], t[2], t[1]))
    I, HD = np.array(I), heads(lambda x, z: height(x, z + 5) * np.minimum(1, 5.2 / (.2 * np.hypot(x, z + 5) + 1.7) / .8) * .95 + CLOUD - .012 * np.maximum(0, np.hypot(x, z + 5) - 14) ** .9)
    m = P[I].mean(1)
    k = np.floor((np.degrees(np.arctan2(m[:, 0], -m[:, 2])) + 45) / 90).astype(int) % 4      # 0 behind the horn, 1 right, 2 over the edge, 3 left
    for q in range(4):
        u, i = np.unique(I[k == q], return_inverse=True)
        PP, CC, II, c0 = [P[u]], [C[u]], [i.reshape(-1, 3)], len(u)
        for p, c, f, w in HD:
            if w == q:
                PP.append(p), CC.append(c), II.append(f + c0)
                c0 += len(p)
        out.append(raw(np.concatenate(PP), np.concatenate(CC), np.concatenate(II)))
    return out


_p = np.random.RandomState(21)
PEAKS = [(-180 + 360 * (i + _p.uniform(-.3, .3)) / 26, [70, 150, 105, 235][i % 4] * _p.uniform(.85, 1.2), i + 3) for i in range(26)]
_q, PEAKS = PEAKS, []
for a, r, s in _q:
    H = [.150, .115, .135, .115][s % 4] * r * _p.uniform(.8, 1.2) + 4.0
    PEAKS.append((a, r, H, 1, s))
    for k in range(2 + s % 2):
        b = _p.uniform(-1.25, 1.25)
        PEAKS.append((a + math.degrees(b * H / r), r * _p.uniform(.93, 1.07), H * _p.uniform(.48, .80), 0, s * 7 + k))


def peak(deg, r, H, seed):
    """the faces of one mountain top (they look out), the foot 3 m deep in the clouds"""
    rs = np.random.RandomState(seed)
    w = H * rs.uniform(2.3, 3.1)
    a = math.radians(deg)
    cx, cz = r * math.sin(a), -r * math.cos(a) - 5
    n = 8
    ang = (np.arange(n) + rs.uniform(-.28, .28, n)) / n * 2 * math.pi
    rad = np.where(np.arange(n) % 2 == 0, 1.0, .56) * rs.uniform(.80, 1.16, n) * w / 2
    lean = np.array((rs.uniform(-.10, .10) * w, rs.uniform(-.06, .06) * w))
    lev = [(1.0, 0.0), (.62, .36), (.33, .66), (.0, 1.0)]
    P = np.zeros((4, n, 3))
    for j, (s, h) in enumerate(lev):
        js = rs.uniform(-.05, .05, n) if 0 < j < 3 else np.zeros(n)
        q = s * rad * (1 + (js * 1.5))
        P[j, :, 0], P[j, :, 1], P[j, :, 2] = cx + q * np.cos(ang) + lean[0] * h, (h + js) * H * 1 - (0 if j else 3), cz + q * np.sin(ang) + lean[1] * h
    T = []
    for j in range(3):
        for i in range(n):
            k = (i + 1) % n
            A, B_, C_, D = P[j, i], P[j, k], P[j + 1, i], P[j + 1, k]
            T += [(A, B_, C_)] + ([(B_, D, C_)] if j < 2 else [])
    mid, out = np.array((cx, H * .3, cz)), []
    for t in T:
        t = np.array(t)
        m = np.cross(t[1] - t[0], t[2] - t[0])
        out.append(t[::-1] if m @ (t.mean(0) - mid) < 0 else t)
    out = np.array(out)
    m = np.cross(out[:, 1] - out[:, 0], out[:, 2] - out[:, 0])
    return out, m / np.linalg.norm(m, axis=1, keepdims=True), cx, cz, np.array((0, CLOUD - .012 * max(0, r - 14) ** .9 - .3, 0))


def places():
    """where the peaks stand. Two faces of two peaks that cut each other almost flat flicker far away: the smaller peak then stands a little beside its place"""
    done, rs, tr = [], np.random.RandomState(77), lambda t: BVHTree.FromPolygons([tuple(p) for p in t.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(t))])
    moved = 0
    for big in (1, 0):
        for deg, r, H, b, seed in PEAKS:
            if b != big:
                continue
            best = None
            for k in range(40):
                q = min(1, k / 12)
                a_, r_ = deg + q * rs.uniform(-1, 1) * math.degrees(.9 * H / r), r * (1 + q * rs.uniform(-.10, .10))
                t, m, cx, cz, up = peak(a_, r_, H, seed)
                t = t + up
                see = (m * -t.mean(1)).sum(1) > 0                                         # the faces that look to the middle
                tree, flat = tr(t), 90.0
                for t2, m2, see2, tree2 in (d[1] for d in done):
                    for i, j in tree.overlap(tree2):
                        if see[i] and see2[j]:
                            flat = min(flat, math.degrees(math.acos(min(1, float(m[i] @ m2[j])))))
                if best is None or flat > best[0]:
                    best = (flat, (a_, r_, H, seed), (t, m, see, tree), k)
                if flat > 16:
                    break
            moved += best[3] > 0
            done.append(best[1:3])
    print('KIT peaks', len(done), 'moved', moved)
    return [d[0] for d in done]


def cutup(poly):
    """a flat round outline that may have points in the middle of its edges -> n - 2 triangles, none of them without area"""
    big = max(np.linalg.norm(p - q) for p in poly for q in poly) ** 2
    size = lambda i, j, k: np.linalg.norm(np.cross(poly[j] - poly[i], poly[k] - poly[i])) / big

    def go(L, eps):
        if len(L) == 3:
            return [tuple(L)] if size(*L) > eps else None
        for i in range(len(L)):
            t = (L[i - 1], L[i], L[(i + 1) % len(L)])
            if size(*t) > eps:
                r = go(L[:i] + L[i + 1:], eps)
                if r is not None:
                    return [t] + r
        return None
    for eps in (.02, .004, .0005, 1e-5):
        r = go(list(range(len(poly))), eps)
        if r is not None:
            return poly, r
    return poly, []


def peaks():
    """mountain tops that look out of the clouds: big flat faces, snow on the upper part with a zigzag edge, their feet fade into the cloud"""
    out = [[], [], [], []]
    for deg, r, H, seed in places():
        T, MM, cx, cz, up = peak(deg, r, H, seed)
        V, K, I = [], [], []
        line = [H * (.50 + .10 * math.sin(seed + 9 * math.atan2(t.mean(0)[2] - cz, t.mean(0)[0] - cx))) for t in T]
        key = lambda a, b: tuple(sorted((tuple(np.round(a, 4)), tuple(np.round(b, 4)))))
        cut = {}                                                                         # what both faces of an edge cut out of it: each gets the other's point too, so no gap opens between them
        for t, l in zip(T, line):
            for a_, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if (a_[1] >= l) != (b_[1] >= l):
                    k_ = key(a_, b_)
                    p, q = (np.array(x) for x in k_)
                    cut.setdefault(k_, []).append(p + (q - p) * (l - p[1]) / (q[1] - p[1]))
        for t, m, l_ in zip(T, MM, line):
            l = float(np.clip(m @ np.array(SUN) * .9 + .32, 0, 1))
            rock = hx('#46549a') * (1 - l) + hx('#959fc6') * l
            snow = hx('#9fb6ea') * (1 - l) + hx('#fffdf6') * l
            ring = []
            for a_, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                ring.append(a_)
                ring += sorted(cut.get(key(a_, b_), []), key=lambda p: float(np.linalg.norm(p - a_)))
            for up_ in (0, 1):
                q = [p for p in ring if (p[1] >= l_ - 1e-5 if up_ else p[1] <= l_ + 1e-5)]
                q = [p for i, p in enumerate(q) if np.linalg.norm(p - q[i - 1]) > 1e-4]
                if len(q) < 3:
                    continue
                q, L = cutup(q)
                k0 = len(V)
                for p in q:
                    f = float(sst(np.float32(H * .30), np.float32(-1.0), np.float32(p[1])))
                    V.append(p), K.append((snow if up_ else rock) * (1 - f) + hx('#c9d5f4') * f)
                I += [(k0 + a_, k0 + b_, k0 + c_) for a_, b_, c_ in L]
        V, K = np.array(V) + up, np.array(K)
        K = hazy(K, np.full(len(V), float(r)), V, 30, 460, .62)
        out[int(math.floor((deg + 45) / 90)) % 4].append((V, K, np.array(I)))
    R = []
    for L in out:
        o, P, C, I = 0, [], [], []
        for v, k, i in L:
            P.append(v), C.append(k), I.append(i + o)
            o += len(v)
        R.append(raw(np.concatenate(P), np.concatenate(C), np.concatenate(I)))
    return R


def sun():
    """a disc with its light round it, added to the sky: colour = how much"""
    D = V3((.150, .172, -.975)).normalized() * 700
    u = D.cross(V3((0, 1, 0))).normalized()
    w = u.cross(D).normalized()
    warm = lambda h, a: (*hexl(h), a)
    P, C, I = [tuple(D)], [warm('#fffdf2', 1)], []
    ring = [(21, warm('#fffbe6', 1)), (24, warm('#fff3cc', .80)), (46, warm('#ffeebf', .50)), (88, warm('#ffe9b8', .26)), (150, warm('#ffe8c0', .10)), (240, warm('#ffe8c8', 0))]
    n = 40
    for r, c in ring:
        for i in range(n):
            a = 2 * math.pi * i / n
            P.append(tuple(D + u * (r * math.cos(a)) + w * (r * math.sin(a))))
            C.append(c)
    for i in range(n):
        I.append((0, 1 + i, 1 + (i + 1) % n))
    for j in range(len(ring) - 1):
        for i in range(n):
            a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n
            I += [(a, a + n, b), (b, a + n, b + n)]
    I = np.array(I)
    P_ = np.array(P)
    nn = np.cross(P_[I[0][1]] - P_[I[0][0]], P_[I[0][2]] - P_[I[0][0]])
    if nn @ np.array(D) > 0:
        I = I[:, ::-1]
    return raw(P_, C, I, 'M_ToyHalo')


# ------------------------------------------------------------------
FLAGS = ((CREST[0], CREST[1], 3.3, 'Flag_Top', 1.0, 'orange'), (-3.05, -1.95, 2.55, 'Flag_Side', .72, 'yellow'))      # two colours: seen from the side they stand one behind the other


def build(node):
    N = []

    def add(name, meshes, at=(0, 0, 0)):
        N.append(dict(name=name, at=at, mesh=meshes))
        COUNT.append((name, sum(len(m[1][3]) for m in meshes)))
    for k, v in mountain().items():
        add(k, v)
    N.append(node('Podium', podium(), reach=.4))
    a, x, d = 22, 5.45, -8.35
    z = top(x - .7, d + .9) + .02
    D = fix(deck())
    s = .42 + .98
    w, dp = 3.0, 2.3
    D.add(lights([(-w / 2 + .07, -dp / 2 + .10, s - .02), (-w / 2 + .07, dp / 2 - .07, s - .02), (w / 2 - .07, dp / 2 - .07, s - .02), (w / 2 - .07, -dp / 2 + .10, s - .02)], .16, 7))
    D.move(rot=(0, 0, a)).move(loc=(x, -d, z))
    N.append(node('Deck', D, reach=.35))
    R = lambda px, py: (x + px * math.cos(math.radians(a)) - py * math.sin(math.radians(a)), -d + px * math.sin(math.radians(a)) + py * math.cos(math.radians(a)), z + .42)
    for k, (i, px, py, f) in enumerate(((3, -.35, -.25, -12), (0, .62, .10, 14))):
        N.append(node('Folk_T%d_%s' % (k, FOLK[i][0]), man(*FOLK[i], lite=True).move(rot=(0, 0, f)), at=R(px, py), reach=.30))
    T_ = [put(tree(2.0, seed=4, snow=.5, lite=True), -3.15, -7.7, 0, .15, .03), put(pack('orange', 'teal', 'yellow', lite=True), 3.15, -5.2, 24), put(coil('ropeb', seed=3, lite=True), 3.62, -4.75, 40, .16, .01, 1.05)]
    g = Geo()
    for t in T_:
        g.add(t)
    N.append(node('TopThings', g, reach=.35))
    E = {'Podium_%d' % (i + 1): (x_, 3.0, h) for i, (x_, h, _, _) in enumerate(STEPS)}
    E['Podium_Spot'] = (0, 3.0, 0)
    for x_, d_, L, name, k, c_ in FLAGS:
        z_ = top(x_, d_)
        print('KIT flag', name, 'stands at', round(z_, 2))
        N.append(node(name + '_Pole', flagpole(L), at=(x_, -d_, z_)))
        N.append(node(name, flag(k=k, c=c_), at=(x_ + .035, -d_, z_ + L - .06)))
    for i, m in enumerate(clouds()):
        add('Clouds_%d' % i, [m])
    for i, m in enumerate(peaks()):
        add('Peaks_%d' % i, [m])
    add('Sun', [sun()])
    E_ = around((-8, .35, -14), (8, 4.6, 9), 70) + around((-8, -6, 1.2), (8, 1, 14), 40) + around((-4, .6, -13), (4, 3.6, -5), 30) + [tuple(SUN * 160)] * 1      # where a lens can be: on the top, below its edge, in front of the podium; and the sun (what it sees throws the shadows)
    T_ = [e for p in zip(around((-7, .4, -13), (7, 4.4, 8), 48, 5), around((-7, -5, 1.4), (7, .9, 13), 48, 6)) for e in p]
    seen(N, [(-x, y, -d) for x, y, d in E_], ('Folk', 'Flag', 'Sun'), proof=[(-x, y, -d) for x, y, d in T_])
    COUNT[:] = [(n['name'], sum(len(m[1][3]) for m in n['mesh'])) for n in N if n.get('mesh')]
    print('KIT items', COUNT)
    INFO['sun'] = [round(-SUN[0], 4), round(SUN[1], 4), round(-SUN[2], 4)]
    return N, E
