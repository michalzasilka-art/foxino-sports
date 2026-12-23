"""BASE CAMP at the foot of world 1, on Blender F's shelf (y about -0.17) and on two lower terraces of its own, left and right in front of it (y about -0.95): the drop in the middle stays open.
Places: x = right on the screen (Blender F's X), d = metres in front of the plane of the holds; heights are measured on the ground itself.
The four routes (x -4.65, -1.7, 1.7, 4.65) stay free: only their crash mats lie there. Cut into left, middle and right, so the upright phone draws only what it sees."""
from things import *
from folk import FOLK, man
from rock import Block as B, Wall, shade
from dress import rock_mesh, cushion_mesh, Both, NATURE, game
import plants

WORLD = True
LANES = (1.7, -1.7, 4.65, -4.65)
CREW = ('orange', 'blue', 'yellow', 'purple')
INFO, COUNT = {}, []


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
    r = rock_mesh(W, 1050, hid, near=near)
    g = cushion_mesh(W, G, 480, hid, near=near)
    V, F = [], []
    for P, _, _, _, I in (r, g):
        F += (I + len(V)).tolist()
        V += [(x, -d, y) for x, y, d in P.tolist()]
    import set_lib
    set_lib._gt['terrace'] = BVHTree.FromPolygons(V, F)
    b, rs = plants.Bag(), np.random.RandomState(8)
    for x, d in ((-3.75, 3.95), (-4.9, 4.2), (-7.9, 3.9), (-8.3, 2.9), (4.95, 3.55), (6.4, 3.8), (8.3, 3.1), (-6.4, 4.22), (7.6, 3.6)):
        h = ground_(x, d)
        z, r5 = rs.uniform(.20, .34), np.random.RandomState(int(abs(x) * 100))
        for _ in range(6 * 4):                                # (the flowers stay where they were with six blades)
            rs.uniform()
        plants.tuft(b, np.array((x, h - .03, d)), r5, z, 5, o=.95)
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


# who stands where: which of folk.py, x, d, face (0 = toward the lens, 180 = toward the wall)
WHO = [(2, .62, 1.02, 205), (1, 2.86, .60, 128), (4, 3.78, .92, 215), (0, -3.72, 1.50, 158), (3, -2.92, .90, 200), (0, 5.72, 1.30, 200), (4, -5.62, 1.98, 160), (5, -4.10, 2.90, 20), (1, 6.22, 2.86, 165)]


def build(node):
    T_ = terraces()
    P = {'L': [], 'M': [], 'R': []}                            # M = all the upright phone sees at the start (x -1 .. 4)
    for i, x in enumerate(LANES):
        P[('M', 'L', 'R', 'L')[i]].append(put(mat(CREW[i], 1.36, 1.04, .19), x, .86, (2, -2, 3, -3)[i], .4, -.01))
    # the shelf round his route: a pack at the pillar, a coil, a helmet; the table with the map; the crate of holds
    P['M'] += [put(pack('teal', 'orange', 'yellow', lite=True), .30, .62, -18), put(coil('ropeb', seed=2, lite=True), .88, 1.62, 40, .16, .01, 1.0), put(helmet('yellow', lite=True), .22, 1.48, 25, .08)]
    H = .66
    t = camptable(1.22, .70, H)
    t.add(fix(trailmap(H, .74, .52)).move(loc=(-.08, -.03, 0))).add(fix(mug('red')).move(rot=(0, 0, 200), loc=(.38, .19, H))).add(fix(flask('blue')).move(loc=(.47, .24, H))).add(fix(lantern()).move(loc=(-.50, .24, H))).add(fix(mug('teal')).move(rot=(0, 0, -40), loc=(.48, -.14, H)))
    P['M'] += [put(t, 3.14, 1.00, 4, .4), put(coil('rope', seed=5, lite=True), 2.92, 1.52, 10, .16, .01, 1.05), put(crate(), 3.72, 1.86, 12, .2)]
    # right: a pack, a helmet; on the terrace a tent, the little tree, a coil
    P['R'] += [put(pack('purple', 'yellow', 'teal', lite=True), 5.80, .62, 14), put(helmet('orange', lite=True), 5.62, 1.52, -35, .1)]
    P['R'] += [put(tent('orange', 'cream', .90, .74, 1.14), 7.25, 3.12, 10, .5), put(tree(1.45, lite=True), 5.55, 3.02, 0, .1), put(coil('ropeb', seed=8, lite=True), 6.02, 3.58, 60, .16, .01, 1.05)]
    # left, on the shelf: a pack, a coil, the crate; on the terrace two tents, the fire with two logs, the lantern
    P['L'] += [put(pack('orange', 'teal', 'cream', lite=True), -3.20, 1.12, -14), put(coil('rope', seed=11, lite=True), -3.02, 1.62, 100, .16, .01, 1.05), put(crate(), -5.70, 1.42, -20, .2), put(helmet('blue', lite=True), -3.80, 1.80, 30, .1)]
    P['L'] += [put(tent('teal', 'cream', .92, .74, 1.16, seed=1), -7.50, 3.10, -14, .5), put(tent('red', 'cream', .76, .66, 1.00, seed=2), -5.55, 2.98, 6, .4), put(fire(), -4.12, 3.50, 0, .05, .0, 1.12), put(log(.72, .10), -4.10, 2.86, 6, .2), put(log(.62, .09), -4.92, 3.86, -62, .2), put(lantern(), -6.48, 3.55, 0, .05, 0, 1.15)]
    # a line of plain little cloths from pole to pole
    for k, (x0, d0, x1, d1, c, h) in {'L': (-8.35, 2.62, -4.70, 2.58, 10, 1.95), 'R': (5.02, 2.62, 8.35, 2.72, 9, 2.30)}.items():
        a, b = low(x0, d0), low(x1, d1)
        P[k] += [fix(pole(h)).move(loc=(x0, -d0, a)), fix(pole(h)).move(loc=(x1, -d1, b)), garland((x0, -d0, a + h - .05), (x1, -d1, b + h - .05), .30, n=c)]      # (right: over the star of the little tree)
    N = []
    for k, L in P.items():
        g = Geo()
        for q in L:
            g.add(q)
        n = node('Camp_' + k, g, reach=.40)
        n['mesh'] = list(T_.get(k, [])) + n['mesh']
        N.append(n)
    f = V3((-4.12, -3.50, low(-4.12, 3.50, .05)))
    N.append(node('Flames', flames(), at=f, gain=1))
    for k, (i, x, d, a) in enumerate(WHO):
        up = .0 if FOLK[i][0] != 'sit' else .0
        N.append(node('Folk_%d_%s' % (k, FOLK[i][0]), man(*FOLK[i], lite=True).move(rot=(0, 0, a)), at=(x, -d, low(x, d, .1) + up), reach=.30))
    print('KIT items', sorted(COUNT, reverse=True))
    return N, {'Fire': f}
