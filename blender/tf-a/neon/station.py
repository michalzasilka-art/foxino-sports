"""what the two meet on the way: rings with a word, boards that become a bridge, the lamp the moth hugs, a traffic light with a face, sparks that show the way. Front = -z"""
from neon_lib import *
RING = 4.0
def ring(q, nm):      # one flies through along z; y = 0 is its middle; free inside 7.4 m
    n = 28 if q == 2 else 14; h = [torus(RING + 0.18, 0.30, "tint", n, 6 if q == 2 else 4), torus(RING - 0.14, 0.09, "tone", n, 3, ao=1)]
    if q == 2: h += [ball(0.40, 7, "cream", (1, 1, 1), 3).tf(t=((RING + .18) * C(a), (RING + .18) * S(a), 0)) for a in np.linspace(0, 2 * PI, 6, endpoint=False)]
    y = RING + 2.05; w = plate(rrect(4.3, 1.75, 0.6, 3 if q == 2 else 1), 0.14, "cream", "tint", "tint", "tone" if q == 2 else None, 0.06, inset=0.10).tf(X(-90)); sg = [w] + [tube([(x, -0.7, 0), (x, -1.5, 0)], 0.10, 5 if q == 2 else 3, "tint") for x in (-1.2, 1.2)]
    return Node(nm(), h + tf(sg, None, (0, y, 0)), O, [Node(nm("face"), [card(3.7, 1.2, -0.150), card(3.7, 1.2, 0.150, True)], (0, y, 0))])      # one picture, both sides of the plate can be read
def board(q, nm):     # hinge at y = 0, z = 0. flap.rotation.x: 0 = it stands and shows its word, 90 = it lies ahead (+z) and is a piece of the way, 2.6 x 3.0 m, its upper side then at y = 0
    fl = plate(rrect(2.7, 3.0, 0.45, 4 if q == 2 else 2), 0.15, "cream", "tint", "tint", "tone" if q == 2 else None, 0.06, inset=0.12).tf(X(-90), (0, 1.50, 0.15)); hinge = [tube([(-1.1, 0, 0.15), (1.1, 0, 0.15)], 0.17, 8 if q == 2 else 5, "metal", ("metal", "metal"))]
    foot = [lathe([(0.0, -0.95), (0.42, -0.86), (0.62, -0.50), (0.40, -0.30), (0.30, -0.10), (0, -0.10)], 12 if q == 2 else 7, ["lilac", "dark", "tint", "tint", "tint"], 1, 60).tf(t=(0, 0, 0.15))]
    return Node(nm(), hinge + foot, O, [Node(nm("flap"), [fl], O, [Node(nm("face"), [card(2.3, 1.25, -0.012).tf(t=(0, 1.85, 0))])])])
def lamp_(H):      # H = height of the middle of the ball. 1.95 = the one on the landing place, the moth hugs it; 5.5 = by the way
    def f(q, nm):
        n = 14 if q == 2 else 8; h = H - 1.02; b = [lathe([(0.95, 0), (0.86, 0.20), (0.36, 0.34), (0.17, min(0.7, h * .7)), (0.14, h - 0.30), (0.26, h - 0.20), (0.55, h + 0.04), (0.55, h + 0.16), (0, h + 0.16)], n, ["berry", "berry", "tint", "tint", "tint", "cream", "cream", "dark"], [.7, 1, 1, .9, 1, 1, 1, 1, 1], 50)]
        if q == 2 and H > 4: b += [torus(0.21, 0.05, "cream", 10, 4, "y").tf(t=(0, y, 0)) for y in np.linspace(1.4, h - 1, 3)]
        cap = lathe([(0.92, 0.42), (0.98, 0.50), (0.74, 0.88), (0.28, 1.08), (0.11, 1.28), (0, 1.32)] if q == 2 else [(0.95, 0.46), (0.28, 1.08), (0, 1.3)], n, ["cream", "tint", "tint", "berry", "berry"] if q == 2 else ["tint", "berry"], 1, 60); cap = [cap, lathe([(0.92, 0.42), (0, 0.66)], n, "cream", .8, 60)]
        return Node(nm(), b, O, [Node(nm("ball"), [ball(0.88, n, "lamp", (1, 1, 1), 7 if q == 2 else 4, ao=[1] * (8 if q == 2 else 5))], (0, H, 0)), Node(nm("cap"), cap, (0, H, 0))])
    return f
def signal(q, nm):    # three lamps, each with a lid: shut = out. top to bottom: 1 stop (berry), 2 wait (honey), 3 go (mint)
    n = 12 if q == 2 else 7; b = [plate(rrect(1.9, 4.9, 0.9, 5 if q == 2 else 2), 0.42, "tint", "cream", "cream", None, 0.16).tf(X(-90)), tube([(0, -2.4, 0), (0, -4.4, 0)], 0.16, 7 if q == 2 else 5, "metal"), lathe([(0.9, -4.7), (0.8, -4.45), (0.25, -4.35), (0, -4.35)], n, "berry", 1, 50)]; kids = []
    for k, (y, m) in enumerate(((1.45, "rose"), (0, "lamp"), (-1.45, "mint")), 1):
        b.append(lathe([(0.72, 0.36), (0.72, 0.52), (0.60, 0.52), (0.58, 0.44)], n, ["cream", "cream", "dark"], 1, 40).tf(X(-90), (0, y, 0))); kids += [Node(nm("lamp-%d" % k), [lathe([(0.58, 0), (0.42, 0.22), (0, 0.32)], n, m, 1, 80).tf(X(-90))], (0, y, -0.44)), Node(nm("lid-%d" % k), lid(0.66, q, "tint"), (0, y, -0.44))]
    return Node(nm(), b, O, kids)
def spark(q): return [bead(0.24, "tone", 6) if q == 2 else lathe([(0, -0.25), (0.25, 0), (0, 0.25)], 4, "tone", 1, 85)] + ([torus(0.42, 0.035, "lamp", 10, 3)] if q == 2 else [])
def lantern(q, nm):    # the light one carries, the moth walks after it. Origin = its foot, 0.86 m high, two turquoise handles at the sides (x 0.37, y 0.40)
    n = 12 if q == 2 else 7; b = [lathe([(0, 0), (0.17, 0), (0.24, 0.06), (0.24, 0.12), (0.16, 0.14)], n, ["deep", "tint", "tint", "cream"], 1, 50), lathe([(0.16, 0.66), (0.25, 0.68), (0.23, 0.76), (0.07, 0.82), (0, 0.83)], n, ["cream", "tint", "tint", "berry"], 1, 50), lathe([(0.15, 0.13), (0.27, 0.24), (0.31, 0.40), (0.27, 0.56), (0.15, 0.67)], n, "lamp", [1] * 5, 70)]
    if q == 2: b += [torus(0.075, 0.02, "metal", 8, 4).tf(t=(0, 0.89, 0)), torus(0.315, 0.022, "tint", 12, 4, "y").tf(t=(0, 0.40, 0))]
    for s in (1, -1): b += [tube([(s * 0.30, 0.30, 0), (s * 0.41, 0.33, 0), (s * 0.41, 0.47, 0), (s * 0.30, 0.50, 0)], 0.03, 5 if q == 2 else 3, "use")]
    return Node(nm(), b, O, [])
for n_, f in (("ring", ring), ("board", board), ("lamp", lamp_(1.95)), ("lamp-post", lamp_(5.5)), ("signal", signal), ("lantern", lantern)): thing(n_, f)
add("spark", spark)

def moon_(q, nm):      # the biggest lamp of the world, radius 10 m (scale the whole thing). Its face looks to -z. It sleeps; when they come it opens its eyes
    R_ = 10.0; hi = q == 2; on = lambda x, y, k=1.0: (x * R_, y * R_, -R_ * k * math.sqrt(max(0, 1 - x * x - y * y)))
    def spot(x, y, r, mat, k=1.0, n=14, h=0.10):      # a round soft place that lies on the ball
        p = np.array(on(x, y)); d = p / np.linalg.norm(p); u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(u, d); M = np.stack([u, d, v], 1); return lathe([(r, -0.12 * r), (r * 0.86, h * r), (0, h * r * 1.3)], n if hi else 8, mat, 1, 80).tf(M @ np.diag([1, 1, k]), p * 0.997)
    b = [ball(R_, 30 if hi else 16, "tone", rows=16 if hi else 8, ao=[1] * (17 if hi else 9))] + [spot(x, y, r, "lamp") for x, y, r in ((-0.52, 0.62, 1.7), (0.30, 0.80, 1.1), (0.72, 0.48, 1.4), (-0.80, 0.10, 1.2), (0.50, -0.74, 1.5), (-0.42, -0.80, 1.1))] + [spot(s * 0.52, -0.20, 1.25, "rose", 0.7) for s in (1, -1)]
    line = lambda P, r: tube([on(x, y, 1.004) for x, y in P], r, 6 if hi else 4, "deep", ("deep", "deep")); arc = lambda cx, cy, w, h, a0, a1: [(cx + w * C(a), cy + h * S(a)) for a in np.linspace(rad(a0), rad(a1), 9 if hi else 5)]
    return Node(nm(), b, O, [Node(nm("smile"), [line(arc(0, -0.20, 0.20, 0.15, 200, 340), 0.24)]), Node(nm("asleep"), [line(arc(s * 0.29, 0.10, 0.14, 0.08, 195, 345), 0.24) for s in (1, -1)]), Node(nm("awake"), [f for s in (1, -1) for f in (spot(s * 0.29, 0.10, 1.75, "cream", 1.12, 16, 0.12), spot(s * 0.28, 0.11, 1.30, "eye", 1.1, 14, 0.24), spot(s * 0.272, 0.115, 0.86, "dark", 1.1, 12, 0.50), spot(s * 0.272 + 0.03, 0.150, 0.26, "tone", 1, 8, 1.9))])])
thing("moon", moon_)
