"""BASE CAMP at the foot of world 1, on Blender F's shelf (y about -0.17) and on two lower terraces of its own, left and right in front of it (y about -0.95): the drop in the middle stays open.
Places: x = right on the screen (Blender F's X), d = metres in front of the plane of the holds; heights are measured on the ground itself.
The four routes (x -4.65, -1.7, 1.7, 4.65) stay free: only their crash mats lie there. Cut into left, middle and right, so the upright phone draws only what it sees."""
from things import *
from rock import Block as B, Wall, shade
from dress import rock_mesh, cushion_mesh, Both, NATURE, game
import plants

WORLD = True
LANES = (1.7, -1.7, 4.65, -4.65)
CREW = ('orange', 'blue', 'yellow', 'purple')
SEATS, INFO, COUNT = [], {}, []                               # SEATS: for the crowd kit


def terraces():
    """two broad stones with grass on top, in Blender F's way; their feet run back into his cliff"""
    W = Wall((-9.6, -8.6, .4), (9.6, -.35, 5.2), .075)
    S = dict(e=.22, st=0.0, fac=.12, nf=2)
    W.add(B(-8.9, -3.3, -3.4, -1.32, 4.35, ty=.02, tx=.04, sb=.75, sl=.6, sr=.5, rb=.10, cut=dict(tl=1.3, br=.7), **S),
          B(-8.0, -4.2, -7.6, -2.4, 3.2, tx=.06, sb=1.5, sl=.7, sr=.6, e=.25, fac=.3),
          B(4.6, 8.8, -2.9, -1.22, 3.95, tx=-.05, sb=.75, sl=.4, sr=.7, rb=-.08, cut=dict(tr=1.1, bl=.7), **S),
          B(5.3, 8.1, -6.4, -2.1, 2.95, tx=-.06, sb=1.4, sl=.6, sr=.6, e=.25, fac=.3), k=.14)
    W.soften(.03, 2.4, 3)
    G = W.cushion(.36, .27, lambda x, y, d: np.minimum(.5, .75 * (d + .4)) * (y > -1.9))
    X, Y, Z = np.meshgrid(*W.ax, indexing='ij', sparse=True)
    top = np.where(X < 0, -.95, -.85)
    G.D = smax(G.D, Y - top, .06)
    cliff = lambda P: np.where(P[:, 1] > -1.6, 2.25, 1.9) * 0 + (P[:, 2] - np.where(P[:, 1] > -1.6, 2.25, 1.8))
    near = Both(W.g, cliff)
    hid = lambda P: P[:, 2] < 1.5
    r = rock_mesh(W, 1500, hid, near=near)
    g = cushion_mesh(W, G, 620, hid, near=near)
    V, F = [], []
    for P, _, _, _, I in (r, g):
        F += (I + len(V)).tolist()
        V += [(x, -d, y) for x, y, d in P.tolist()]
    import set_lib
    set_lib._gt['terrace'] = BVHTree.FromPolygons(V, F)
    b, rs = plants.Bag(), np.random.RandomState(8)
    for x, d in ((-3.75, 3.95), (-4.9, 4.2), (-7.9, 3.9), (-8.3, 2.9), (4.95, 3.55), (6.4, 3.8), (8.3, 3.1), (-6.4, 4.22), (7.6, 3.6)):
        h = ground_(x, d)
        plants.tuft(b, np.array((x, h - .03, d)), rs, rs.uniform(.20, .34), 6, o=.95)
        if rs.uniform() < .6:
            for _ in range(2):
                plants.flower(b, np.array((x + rs.uniform(-.25, .25), h - .01, d + rs.uniform(-.15, .05))), rs, hexl_(("#f7a8c4", "#ffd34f", "#fff4e6")[rs.randint(3)]), .085, .2, o=.95)
    lf = [a if i < 3 else a.reshape(-1, 3) for i, a in enumerate(b.out())]
    print('KIT terraces', len(r[4]), len(g[4]), 'plants', len(lf[3]))
    out = {}
    for mat, (P, N, C, I) in (('M_ToyStone', (r[0], r[1], np.concatenate([r[2], r[3][:, None]], 1), r[4])), ('M_ToyGrass', (g[0], g[1], np.concatenate([g[2], g[3][:, None]], 1), g[4])), ('M_ToyLeaf', lf)):
        left = P[I].mean(1)[:, 0] < 0
        for k, s in (('L', left), ('R', ~left)):
            u, i = np.unique(I[s], return_inverse=True)
            out.setdefault(k, []).append((mat, (game(P[u]), game(N[u]), C[u], i.reshape(-1, 3))))
    return out


from vol import hexl as hexl_                                 # noqa


def ground_(x, d):
    import set_lib
    h = [ground(x, d, z=1.6)]
    if 'terrace' in set_lib._gt:
        q = set_lib._gt['terrace'].ray_cast(V3((x, -d, 1.6)), V3((0, 0, -1)))
        h.append(q[0].z if q[0] is not None else None)
    h = [v for v in h if v is not None]
    return max(h) if h else -99


def low(x, d, r=.12):
    """the ground under a thing: a little lower than its middle height, so it never floats"""
    H = sorted(ground_(x + a, d + b) for a in (-r, 0, r) for b in (-r, 0, r))
    return .35 * H[2] + .65 * H[4]


def put(g, x, d, turn=0, r=.12, up=0.0, s=1.0, tip=None):
    COUNT.append((len(g.F), round(x, 2), round(d, 2), round(low(x, d, r), 2)))
    fix(g)
    if tip:
        g.move(rot=tip)
    return g.move(rot=(0, 0, turn), scale=s, loc=(x, -d, low(x, d, r) + up))


def person(x, d, face, how='cheer'):
    """face: 0 = toward the lens, 180 = toward the wall"""
    SEATS.append(dict(x=round(-x, 3), y=round(ground_(x, d), 3), z=round(-d, 3), face=round(math.radians(180 - face), 3), how=how))


def build(node):
    T_ = terraces()
    P = {'L': [], 'M': [], 'R': []}
    for i, x in enumerate(LANES):
        P['L' if x < -3 else 'R' if x > 3 else 'M'].append(put(mat(CREW[i]), x, .82, (2, -2, 3, -3)[i], .4, -.01))
    # the shelf, middle: a pack leans at the pillar, a coil, a helmet
    P['M'] += [put(pack('teal', 'orange', 'yellow'), -.78, 1.18, -22), put(coil('ropeb', seed=2), .72, 1.10, 40, .16, .01), put(helmet('yellow'), .42, .78, 25, .08)]
    # right of him: the table with the map
    tx, td = 3.30, 1.22
    t = camptable()
    t.add(fix(trailmap(.500)).move(loc=(-.10, -.02, 0))).add(fix(mug('red')).move(rot=(0, 0, 200), loc=(.33, .16, .500))).add(fix(flask('blue')).move(loc=(.42, .20, .500))).add(fix(lantern()).move(loc=(-.45, .20, .500))).add(fix(mug('teal')).move(rot=(0, 0, -40), loc=(.42, -.14, .500)))
    P['R'] += [put(t, tx, td, 5, .4), put(coil('rope', seed=5), 2.86, 1.95 if False else 1.40, 10, .16, .01, .9), put(crate(), 3.55, 1.92, 12, .2), put(pack('purple', 'yellow', 'teal'), 5.72, .62, 14), put(helmet('orange'), 5.62, 1.42, -35, .1)]
    # right terrace: a tent, the little tree, a log
    P['R'] += [put(tent('orange', 'cream', .74, .62, .95), 7.15, 3.00, 10, .5), put(tree(1.30), 5.55, 2.95, 0, .1), put(coil('ropeb', seed=8), 5.98, 3.42, 60, .16, .01)]
    # left, on the shelf: a pack, coils, the crate
    P['L'] += [put(pack('orange', 'teal', 'cream'), -3.22, 1.12, -14), put(coil('rope', seed=11), -3.05, 1.60, 100, .16, .01), put(crate(), -5.62, 1.30, -20, .2), put(helmet('blue'), -3.78, 1.75, 30, .1)]
    # left terrace: two tents, the fire with two logs, the lantern
    P['L'] += [put(tent('teal', 'cream', seed=1), -7.35, 3.00, -14, .5), put(tent('red', 'cream', .62, .54, .82, seed=2), -5.55, 2.82, 8, .4), put(fire(), -4.35, 3.45, 0, .05, .0), put(log(), -4.30, 2.85, 6, .2), put(log(.55, .08), -5.05, 3.72, -62, .2), put(lantern(), -6.42, 3.35, 0, .05)]
    # a line of plain little cloths from pole to pole
    for k, (x0, d0, x1, d1, c) in {'L': (-8.25, 2.80, -3.95, 2.70, 11), 'R': (5.02, 2.72, 8.25, 2.80, 9)}.items():
        a, b = low(x0, d0), low(x1, d1)
        P[k] += [fix(pole(1.55)).move(loc=(x0, -d0, a)), fix(pole(1.55)).move(loc=(x1, -d1, b)), garland((x0, -d0, a + 1.50), (x1, -d1, b + 1.50), .26, n=c)]
    N = []
    for k, L in P.items():
        g = Geo()
        for q in L:
            g.add(q)
        n = node('Camp_' + k, g, reach=.40)
        n['mesh'] = list(T_.get(k, [])) + n['mesh']
        N.append(n)
    f = V3((-4.35, -3.45, low(-4.35, 3.45, .05)))
    N.append(node('Flames', flames(), at=f, gain=1))
    for x, d, a in ((2.92, .78, 160), (3.72, .74, 200), (.40, 1.42, 195), (-.42, 1.55, 160), (-2.92, .80, 165), (-3.62, 1.42, 200), (5.75, 1.02, 200), (5.85, 1.75, 165), (-5.70, 1.80, 160), (-3.72, 3.10, 175), (6.25, 2.62, 190), (-6.45, 2.62, 172)):
        person(x, d, a)
    print('KIT items', sorted(COUNT, reverse=True))
    INFO['people'] = SEATS
    return N, {'Fire': f}
