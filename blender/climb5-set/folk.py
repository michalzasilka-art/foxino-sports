"""The people of the base camp, near the lens: 1.58 m tall in down jackets, each a piece of its own with its feet at (0, 0, 0), looking at -y while building. They hop and sway as a whole (the game moves the piece)."""
from things import *

SKIN = {'a': ('#FFD9B8', '#F2B48C', '#C97F6A', '#8A4E58'), 'b': ('#D9A078', '#B87850', '#87503F', '#573338'), 'c': ('#A8745A', '#7F4F3C', '#5B3732', '#3D262C')}
HAIR = {'dark': ('#6B4A44', '#40292C', '#2C1D26', '#1D1420'), 'red': ('#F09A5A', '#C8602E', '#8E3F30', '#5C2A34'), 'fair': ('#F2B958', '#C98436', '#8F552F', '#5E3734')}
for d, k in ((SKIN, 'skin_'), (HAIR, 'hair_')):
    T.RAMPS.update({k + n: v for n, v in d.items()})
    T.LAB.update({k + n: [oklab(s2l(hexrgb(h))) for h in v] for n, v in d.items()})

ARMS = {
    'cheer': (((-.42, -.02, 1.27), (-.44, -.05, 1.58)), ((.42, -.02, 1.27), (.42, -.05, 1.60))),
    'wave': (((-.36, .03, .88), (-.32, -.12, .68)), ((.42, -.02, 1.25), (.52, -.06, 1.55))),
    'point': (((-.43, .07, .90), (-.25, -.08, .76)), ((.38, -.12, 1.20), (.52, -.27, 1.46))),
    'belay': (((-.36, -.02, .86), (-.11, -.28, .96)), ((.36, -.02, .86), (.12, -.30, 1.08))),
    'shout': (((-.40, -.12, 1.10), (-.13, -.25, 1.24)), ((.40, -.12, 1.10), (.13, -.25, 1.24))),
    'sit': (((-.35, -.06, .86), (-.09, -.31, .86)), ((.35, -.06, .86), (.09, -.31, .86))),
}


def man(pose, coat, legs='ink', hat=('bobble', 'red', 'cream'), skin='a', hair='dark', up=22, turn=0, scarf='cream', s=1.0, bag=None, lite=False):
    """lite = for the camp, 60 to 100 pixels tall in the picture: about 1050 triangles, same shape and colours"""
    sit = pose == 'sit'
    dz = -.30 if sit else 0.0
    g = Geo()
    (el, hl), (er, hr) = ARMS[pose]
    sh = .205

    def f(x, y, z):
        q = .018 * np.abs(np.sin((z - .60) * 3.14159 / .118)) - .012                               # the quilting of the jacket
        w = .175 + .052 * sst(.62, 1.02, z) - .10 * sst(1.04, 1.20, z)
        body = np.sqrt((x / w) ** 2 + (y / (w * .80)) ** 2) - 1
        body = smax(body * w * .80 - q, np.abs(z - .875) - .285, .05)
        d = body
        for s_, e, h in ((-1, el, hl), (1, er, hr)):
            a = cap3(x, y, z, (s_ * sh, 0, 1.055), e, .078)
            b = cap3(x, y, z, e, h, .070)
            u = np.array(h) - np.array(e)
            u = u / np.linalg.norm(u)
            t = (x - e[0]) * u[0] + (y - e[1]) * u[1] + (z - e[2]) * u[2]
            d = smin(d, smin(a, b, .03) - .008 * np.abs(np.sin(t * 28)), .035)
        return d
    c = vol(f, (-.64, -.42, .54), (.66, .26, 1.72), .0165, 340 if lite else 520, blur=1)

    if not sit:                                                       # the hem (who sits: the arms lie there)
        for i in cut_z(c, .628, .008):
            if abs(c.V[i].x) < .24:
                c.M[i] = ('ink', None, None, 1.0, 1.0, None, lambda p, n, h, d: ('ink', .5, d * .5))

    def look(p, n, h, d):
        return (coat, .46 + .28 * n.z + .10 * (p.z - .9), d * .45)
    g.add(c.look(coat, fn=look))
    for m, e in ((hl, el), (hr, er)):                         # mittens
        u = (V3(m) - V3(e)).normalized()
        if lite:                                              # cuff and mitten in one
            b = lathe([(.060, -.036), (.088, -.008), (.066, .026), (.064, .058), (.034, .092), (0, .101)], 6)
            b.add(lathe([(.024, -.01), (.024, .03), (0, .058)], 4).move(rot=(0, 55, 0)).move(loc=(.040, 0, .018)))
        else:
            b = lathe([(.040, -.030), (.058, .000), (.062, .040), (.050, .078), (.022, .098), (0, .102)], 8)
            b.add(lathe([(.020, -.02), (.026, .02), (.018, .05), (0, .058)], 6).move(rot=(0, 55, 0)).move(loc=(.040, 0, .018)))
            b.add(lathe([(.060, -.036), (.084, -.028), (.088, -.006), (.082, .014), (.052, .026)], 10))      # the cuff hides where the sleeve ends
        R = V3((0, 0, 1)).rotation_difference(u).to_matrix()
        b.V, b.N = [R @ v + V3(m) + u * .035 for v in b.V], [R @ v for v in b.N]
        g.add(b.look(scarf, fn=lambda p, n, h, d: (scarf, .5 + .3 * n.z, d)))
    # legs and boots
    if sit:
        for k in (-1, 1):
            K = [(k * .10, .02, .70), (k * .115, -.22, .73), (k * .12, -.40, .70), (k * .12, -.43, .52), (k * .12, -.43, .36)]
            g.add((tube(K, [.105, .104, .102, .092, .084], 7, False) if lite else tube(smooth_path(K, 2), [.105, .105, .102, .100, .098, .094, .090, .086, .082], 8, False)).look(legs, fn=lambda p, n, h, d: (legs, .55 + .2 * n.z, d * .5)))
            g.add((boot2 if lite else boot)().move(loc=(k * .12, -.43, .30)))
    else:
        for k in (-1, 1):
            g.add(tube([(k * .080, .0, .66), (k * .100, -.005, .42), (k * .105, .0, .12)], [.119 if lite else .112, .102 if lite else .100, .086], 7 if lite else 9, False).look(legs, fn=grad(legs, .1, .7, .35, .75)))
            g.add((boot2 if lite else boot)().move(rot=(0, 0, k * 10)).move(loc=(k * .108, -.0, 0)))
    # collar, head, face, hair, hat
    g.add(ring_of(.098, .098, .040 if lite else .038, 10 if lite else 14, 4 if lite else 6, 1.0).move(rot=(90, 0, 0)).move(loc=(0, -.004, 1.170)).look(scarf, fn=lambda p, n, h, d: (scarf, .55 + .3 * n.z, d)))
    H = Geo()
    sk, hr_ = 'skin_' + skin, 'hair_' + hair
    H.add((lathe([(0, -.136), (.088, -.104), (.135, -.022), (.136, .040), (.112, .092)], 12, squash=(1, .96)) if lite else lathe([(0, -.135), (.060, -.122), (.108, -.080), (.134, -.020), (.136, .035), (.118, .085), (.070, .125), (0, .138)], 14, squash=(1, .96))).look(sk, fn=lambda p, n, h, d: ('magenta' if False else sk, .58 + .2 * n.z, d)))
    H.add(lathe([(0, -.024), (.022, .000), (0, .023)] if lite else [(0, -.022), (.017, -.012), (.022, .002), (.014, .017), (0, .021)], 5 if lite else 8).move(loc=(0, -.134, -.012)).look(sk, h=.6))
    for k in (-1, 1):
        e = (lathe([(.0170, 0), (0, .0085)], 8) if lite else lathe([(.0165, 0), (.0135, .006), (0, .0085)], 9)).move(scale=(1, 1.35, 1), rot=(90, 0, 0)).move(rot=(0, 0, k * 22)).move(loc=(k * .048, -.1205, .018))
        H.add(e.look('ink', h=.1, ao=0))
        H.add(lathe([(.0060 if lite else .0052, 0), (0, .003)], 3 if lite else 5).move(rot=(90, 0, k * 22)).move(loc=(k * .048 - .004, -.1265 if lite else -.1295, .025 if lite else .027)).look('white', h=1, ao=0))
        H.add(lathe([(0, -.031), (.021, -.012), (.021, .012), (0, .031)] if lite else [(0, -.030), (.020, -.02), (.024, 0), (.018, .022), (0, .030)], 5 if lite else 7).move(loc=(k * .134, .0, .0)).look(sk, h=.5))
    M = [V3((x, -math.sqrt(max(0, .1335 ** 2 - x * x - .045 ** 2)) * .97 - .002, -.045 - .018 * (1 - (x / .042) ** 2))) for x in (-.042, -.026, 0, .026, .042)]
    H.add(tube(M, [.0045, .0068, .0075, .0068, .0045], 3 if lite else 5, not lite).look('red', h=.15, ao=0))
    kind, c1, c2 = hat
    if kind in ('bobble', 'cap'):
        H.add((lathe([(.144, -.045), (.144, .050)], 12, squash=(1, .98)).cull(lambda c_, n: c_.y > -.030) if lite else lathe([(.142, -.045), (.146, -.010), (.142, .050)], 14, squash=(1, .98)).cull(lambda c_, n: c_.y > -.045 or c_.z > .035)).look(hr_, h=.5))
    if kind == 'bobble':
        H.add(lathe([(.134, .030), (.158, .040), (.157, .084), (.138, .094)] if lite else [(.138, .030), (.155, .036), (.158, .062), (.154, .088), (.140, .092)], 11 if lite else 16).look(c2, fn=lambda p, n, h, d: (c2, .55 + .3 * n.z, d)))
        H.add(lathe([(.144, .086), (.128, .142), (.072, .188), (0, .203)] if lite else [(.143, .086), (.138, .120), (.110, .165), (.060, .194), (0, .203)], 11 if lite else 16).look(c1, fn=lambda p, n, h, d: (c1, .5 + .35 * n.z, d)))
        H.add(lathe([(0, -.043), (.043, -.015), (.040, .020), (0, .044)] if lite else [(0, -.044), (.030, -.034), (.045, 0), (.034, .032), (0, .046)], 7 if lite else 8).move(loc=(0, 0, .235)).look(c2, fn=lambda p, n, h, d: (c2, .6 + .3 * n.z, d)))
    elif kind == 'cap':
        H.add(lathe([(.146, .030), (.151, .064), (.124, .130), (0, .169)] if lite else [(.146, .034), (.150, .060), (.136, .115), (.085, .155), (0, .168)], 12 if lite else 16).look(c1, fn=lambda p, n, h, d: (c1, .5 + .35 * n.z, d)))
        b = extrude(round_outline([(-.105, 0), (.105, 0), (.085, .095), (-.085, .095)], .05, 1 if lite else 3), .016, .005, not lite).move(rot=(-80, 0, 0)).move(rot=(180, 0, 0)).move(loc=(0, -.120, .048))
        H.add(b.look(c2, fn=lambda p, n, h, d: (c2, .55 + .3 * n.z, d)))
    elif kind == 'helmet':
        h = helmet(c1, lite).move(scale=1.42).move(loc=(0, .010, .010))
        H.add(h)
        for k in (-1, 1):
            H.add(tube([(k * .135, -.02, .03), (k * .122, -.05, -.06), (k * .05, -.085, -.118), (0, -.092, -.126)], .008 if lite else .007, 3 if lite else 4, False).look('ink', h=.5, ao=0))
        H.add(lathe([(.141, -.06), (.141, .040)] if lite else [(.139, -.06), (.143, -.01), (.139, .040)], 12 if lite else 14).cull(lambda c_, n: c_.y > .0).look(hr_, h=.5))
    else:                                                      # a bun
        H.add(vol(lambda x, y, z: smin(np.maximum(ell(x, y, z - .012, .150, .148, .150), -ell(x, y + .115, z + .030, .108, .095, .102)), ell(x, y - .085, z - .165, .062, .062, .056), .010) - .004 * np.sin(np.arctan2(x, .16 - z) * 22), (-.17, -.17, -.17), (.17, .18, .25), .0125, 190 if lite else 330, blur=1, drop=lambda P: ell(P[:, 0], P[:, 1], P[:, 2], .128, .122, .13) < 0).look(hr_, fn=lambda p, n, h, d: (hr_, .5 + .35 * n.z, d)))
        H.add(lathe([(.148, -.016), (.162, .000), (.149, .016)] if lite else [(.150, -.017), (.158, -.013), (.159, .013), (.151, .017)], 14 if lite else 16, squash=(1, .985)).move(rot=(-24, 0, 0)).move(loc=(0, .004, .052)).look(c1, fn=lambda p, n, h, d: (c1, .6 + .3 * n.z, d * .4)))
    fix(H)
    H.move(rot=(-up, 0, turn)).move(loc=(0, -.012, 1.340))
    g.add(H)
    if sit:
        g.add(fix(mug('red')).move(scale=1.15, loc=(0, -.335, .885)))
    if bag:
        g.add(fix(pack(*bag, lite=lite)).move(scale=.80).move(rot=(4, 0, 180)).move(loc=(0, .215, .660)))
    for i, v in enumerate(g.V):
        g.V[i] = V3((v.x, v.y, v.z + dz))
    return g.move(scale=s) if s != 1 else g


def boot2():
    """the light boot: four rings of eight points, a cream sole with a clean edge"""
    g, E = Geo(), [(-math.sin(math.tau * i / 8), -math.cos(math.tau * i / 8)) for i in range(8)]
    ring = lambda q, y, l, w, z, u: [q.v((x * w, y + e * l, z), (x / w * .07, e / l * .10, u)) for x, e in E]
    q = Geo()
    q.strip(ring(q, -.050, .130, .066, .004, -.1), ring(q, -.050, .132, .068, .028, 0))
    g.add(q.look('cream', fn=lambda p, n, h, d: ('cream', .5 + .3 * n.z, d)))
    q = Geo()
    L = [ring(q, -.050, .130, .066, .028, .1), ring(q, -.044, .112, .064, .072, .9), ring(q, .004, .066, .066, .116, .5), ring(q, .006, .060, .060, .165, 0)]
    for a, b in zip(L, L[1:]):
        q.strip(a, b)
    return g.add(q.look('board', fn=lambda p, n, h, d: ('board', .5 + .3 * n.z, d)))


def boot():
    def f(x, y, z):
        d = smin(ell(x, y + .055, z - .050, .066, .125, .062), ell(x, y - .012, z - .085, .068, .072, .085), .04)
        return smax(d, .004 - z, .012)
    b = vol(f, (-.09, -.21, -.01), (.09, .10, .19), .0125, 110, blur=1)
    for i in cut_z(b, .028, .005):
        b.M[i] = ('cream', None, None, 1.0, 1.0, None, lambda p, n, h, d: ('cream', .5 + .3 * n.z, d))
    return b.look('board', fn=lambda p, n, h, d: ('board', .5 + .3 * n.z, d))


#        pose     coat      legs    hat                          skin hair   up turn scarf     size
FOLK = [('cheer', 'red', 'ink', ('bobble', 'teal', 'cream'), 'a', 'red', 24, 6, 'cream', 1.0, None),
        ('point', 'teal', 'dark', ('cap', 'orange', 'ink'), 'c', 'dark', 26, -8, 'yellow', 1.02, None),
        ('belay', 'yellow', 'ink', ('helmet', 'white', ''), 'b', 'dark', 28, 0, 'orange', 1.0, None),
        ('wave', 'purple', 'dark', ('bun', 'teal', ''), 'a', 'fair', 20, 10, 'cream', .98, ('orange', 'cream', 'teal')),
        ('shout', 'blue', 'ink', ('bobble', 'red', 'cream'), 'b', 'dark', 26, 0, 'red', .82, None),
        ('sit', 'orange', 'dark', ('bobble', 'purple', 'cream'), 'c', 'dark', 6, 14, 'cream', 1.0, None)]


def build(node):
    return [node('Folk_%d' % i, man(*a), reach=.30) for i, a in enumerate(FOLK)], {}
