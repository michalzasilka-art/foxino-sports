"""the glider for two: a big soft moth that loves light. Looks to +z, y = 0 is the middle of its body, its soles 1.25 m below. Mint wings with a berry rim, apricot plush, dark saddle: the two white ones stand out on it.
Few nodes: every node is one drawing"""
from neon_lib import *

# ---------- soft things
def puff(at, d, l, w, mat, q=2, t=0.8, ao=(0.74, 1.06)):
    """a fat round lock of plush: grows from `at` along d, l long, w broad, t = how flat"""
    d = np.asarray(d, float); d = d / np.linalg.norm(d); h = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([0, 1.0, 0]); x = np.cross(d, h); x /= np.linalg.norm(x); z = np.cross(x, d); M = np.stack([x, d, z], 1)
    P = [(0, 0), (0.40, 0.22), (0.50, 0.60), (0.33, 0.90), (0, 1.0)] if q == 2 else [(0, 0), (0.46, 0.35), (0.40, 0.78), (0, 1.0)]; return lathe([(r * w, y * l) for r, y in P], 6 if q == 2 else 5, mat, [ao[0] + (ao[1] - ao[0]) * y for _, y in P], 85).tf(np.diag([1, 1, t])).tf(M, at)
def clip(p, x0, keep):
    """the part of a shape on one side of x = x0 (keep +1: beyond it)"""
    s = Part(p.soft if hasattr(p, "soft") else 45)
    for I, mat, uv in p.F:
        P = [(np.asarray(p.V[i], float), p.A[i]) for i in I]; R = []
        for k in range(len(P)):
            (a, ga), (b, gb) = P[k], P[(k + 1) % len(P)]; da, db = keep * (a[0] - x0), keep * (b[0] - x0)
            if da >= 0: R.append((a, ga))
            if (da > 0) != (db > 0) and da != db: u = da / (da - db); R.append((a + (b - a) * u, ga + (gb - ga) * u))
        if len(R) < 3: continue
        if np.linalg.norm(newell(np.array([v for v, _ in R]))) < 1e-7: continue
        s.face([int(s.add([v], g)[0]) for v, g in R], mat, [(0, .5)] * len(R) if uv else None)
    return s.heal()

# ---------- wings
def petal(L_, W, q, lead=0.0, root=0.40, n=20):
    """outline of a wing that grows along +x from 0: broad near the body too, round outside. lead = how far its front corner reaches out (the front wing of a moth)"""
    n = n if q == 2 else 11; P = []
    for i in range(n):
        a = 2 * PI * i / n; x = L_ * (0.5 - 0.5 * C(a)); k = x / L_; w = W * 0.5 * (root + (1 - root) * sm(0, 0.62, k)); z = w * S(a) * abs(S(a)) ** -0.25 if abs(S(a)) > 1e-9 else 0; P.append((x + lead * 0.5 * k * k * max(0, S(a)), z + lead * k ** 1.5 * (0.5 + 0.5 * S(a))))
    return np.array(P)
def moon(R, w, y, mat, n=8):
    """a crescent that lies flat"""
    a = np.linspace(rad(-118), rad(118), n + 1); o = [(R * C(t), R * S(t)) for t in a]; i = [(R * 0.62 * C(t) - w * 0.15, R * 0.80 * S(t)) for t in a[1:-1]][::-1]; s = Part(30); O_ = s.add([(x, y, z) for x, z in o]); I_ = s.add([(x, y, z) for x, z in i][::-1]); n = len(o)
    for f in [[O_[0], O_[1], I_[0]], [O_[n - 2], O_[n - 1], I_[-1]]] + [[O_[k], O_[k + 1], I_[k], I_[k - 1]] for k in range(1, n - 2)]:
        P = np.array([s.V[k] for k in f]); s.face(f if newell(P)[1] > 0 else f[::-1], mat, [(0, .5)] * len(f))
    return s
def wing(L_, W, q, lead, at, vein=((0.42, 0.75), (-0.22, 0.86))):
    P = petal(L_, W, q, lead); g = [plate(P, 0.06, "tint", "berry", "deep", "mint" if q == 2 else None, 0.035, inset=0.13)]
    if q == 2: g += [tube([(0.10, 0.065, z * 0.3), (L_ * k * 0.6, 0.080, z * 0.8), (L_ * k, 0.065, z + lead * k)], [0.045, 0.032, 0.012], 4, "berry") for z, k in vein] + [moon(0.38, 0.28, 0.072, "road").tf(Y(200), (at[0], 0, at[1]))]
    return g
def lit(at, q): return [moon(0.42, 0.31, 0.092, "lamp", 8 if q == 2 else 4).tf(Y(200), (at[0] - 0.005, 0, at[1]))]      # the moon of a wing, shining: one for every right word
def tail_piece(l, w0, w1, q): P = np.array([(-w0 / 2, 0.05), (w0 / 2, 0.05), (w1 / 2, -l), (-w1 / 2, -l)]); return plate(P[::-1], 0.035, "tint", "berry", "deep", None, 0.02)
def paddle_(q):      # the end of the long tail: narrow above, a round spoon below
    a = np.linspace(0, 2 * PI, 14 if q == 2 else 8, endpoint=False); P = np.array([(0.34 * C(t) * (1 - 0.50 * sm(-0.1, 1.0, S(t))), -0.62 + 0.70 * S(t)) for t in a]); return plate(P, 0.040, "tint", "berry", "deep", "mint" if q == 2 else None, 0.025, inset=0.09)

# ---------- feelers: one soft feather with a scalloped edge, in two parts so that it bends in the wind
STEM = lambda t: np.array([0.66 * t * t + 0.10 * t, 1.36 * t - 0.26 * t * t, -0.26 * t])
def feather(t0, t1, q):
    n = 11 if q == 2 else 4; T = np.linspace(t0, t1, n); w = lambda t, i: (0.05 + 0.27 * S(PI * min(1, 0.10 + 0.92 * t)) ** 0.8) * ((0.74 + 0.26 * (i % 2)) if q == 2 else 0.9); b0 = STEM(t0); side = lambda t: (lambda d: np.array([d[1], -d[0], 0]) / np.hypot(d[0], d[1]))(STEM(min(1, t + .02)) - STEM(t - .02))
    s = Part(60); R = []
    for i, t in enumerate(T):
        c = STEM(t) - b0; x = side(t) * w(t, i); f = np.array([0, 0, 0.035]); R.append(s.add([c + x, c + f * 1.3, c - x, c - f], 0.92 + 0.12 * t))

    for a, b in zip(R, R[1:]): s.strip(a, b, "tint2")
    s.cap(R[0], "tint2", True); s.cap(R[-1], "tint2"); g = [s.out()]
    if q == 2: g.append(tube([STEM(t) - b0 + np.array([0, 0, 0.045]) for t in np.linspace(t0, t1, 5)], np.linspace(0.048, 0.034, 5) if t0 < .1 else np.linspace(0.034, 0.014, 5), 4, "berry", ("berry", "berry")))
    return g

def big_eye(r, q):
    """a big shining eye, looks to +z: dark, honey, cream, two lights in it"""
    if q == 2: return [lathe([(0, r * 1.02), (r * 0.30, r * 0.975), (r * 0.52, r * 0.87), (r * 0.78, r * 0.64), (r * 0.99, r * 0.12), (r * 0.80, -r * 0.60)], 14, ["dark", "dark", "eye", "cream", "cream"], [1, 1, 1, 1, .9, .8], 75).tf(X(90)), lathe([(0, r * 1.065), (r * 0.17, r * 0.98)], 7, "tone", 1, 80).tf(X(90) @ X(-19) @ Z(20)), lathe([(0, r * 1.05), (r * 0.085, r * 1.0)], 5, "tone", 1, 80).tf(X(90) @ X(15) @ Z(-17))]
    return [lathe([(0, r * 1.02), (r * 0.52, r * 0.87), (r * 0.80, r * 0.62), (r * 0.98, 0)], 8, ["dark", "eye", "cream"], 1, 75).tf(X(90)), lathe([(0, r * 1.07), (r * 0.18, r * 0.98)], 4, "tone", 1, 80).tf(X(90) @ X(-19) @ Z(20))]

def moth(q, nm):
    n = 16 if q == 2 else 9; hi = q == 2; ring = lambda k, off=0.0: [2 * PI * (i + off) / k for i in range(k)]
    # the body: flat on top (saddle), fat below
    chest = ball(1, n, "tint2", (1.02, 0.80, 1.32), 8 if hi else 5, ao=None); chest.warp(lambda p: (p[0], p[1] if p[1] < 0.44 else 0.44 + (p[1] - 0.44) * 0.12, p[2]))
    body = [chest, tf(plate(rrect(1.80, 1.70, 0.55, 4 if hi else 2), 0.06, "deep", "berry", "berry", None, 0.04, y=0.54), None, (0, 0, -0.14))]
    if hi: body += [tf(plate(rrect(0.62, 0.66, 0.26, 3), 0.03, "road", "berry", "berry", None, 0.02), None, (s * 0.44, 0.60, -0.14)) for s in (1, -1)]      # where they stand, two soft mats
    body.append(tube([(0.86, 0.50, -0.30), (0.92, 0.92, -0.62), (0.72, 1.14, -0.88), (0.26, 1.20, -0.98), (-0.26, 1.20, -0.98), (-0.72, 1.14, -0.88), (-0.92, 0.92, -0.62), (-0.86, 0.50, -0.30)], 0.085, 6 if hi else 4, "berry"))      # a soft rail behind them
    # the plush collar: two rows of fat round locks, light between them
    cy = 0.06; at = lambda a, r, z: np.array([r * C(a), cy + r * 0.92 * S(a), z])
    for k, off, r, z, l, w, m, back in (((9, 0.0, 0.52, 0.90, 0.80, 0.74, "cream", -0.70), (9, 0.5, 0.42, 1.20, 0.74, 0.70, "cream", -0.30)) if hi else ((8, 0.0, 0.54, 1.00, 0.78, 0.84, "cream", -0.50),)):
        for a in ring(k, off): body.append(puff(at(a, r, z), (C(a), 0.92 * S(a), back), l, w, m, q))
    kids = [Node(nm("collar"), [torus(1.12, 0.13, "lamp", 20 if hi else 10, 6 if hi else 4).tf(np.diag([1, 0.94, 1]))], (0, cy, 1.02))]      # a ring of light in the plush
    # the head: two big eyes, rosy cheeks, a small smile
    hd = [ball(0.84, n, "tint2", (1.06, 0.93, 0.92), 7 if hi else 4)]; EX, EY, EZ, ER = 0.44, 0.14, 0.42, 0.47
    for s in (1, -1): hd += tf(big_eye(ER, q), Y(s * 24) @ X(-6), (s * EX, EY, EZ))
    if hi:
        hd += [tube([(0.21 * C(a), -0.33 + 0.13 * S(a), 0.745 - 0.10 * C(a) ** 2) for a in np.linspace(rad(196), rad(344), 7)], 0.030, 4, "deep", ("deep", "deep")), *[ball(0.15, 8, "rose", (1, 0.72, 0.4), 4).tf(Y(s * 44), (s * 0.60, -0.28, 0.50)) for s in (1, -1)]]
        hd += [puff((x, 0.62, 0.16 + z), (x * 1.6, 1, 0.55), l, 0.30, "cream", 2) for x, z, l in ((0, 0.10, 0.40), (0.19, 0.0, 0.32), (-0.19, 0.0, 0.32))]
    LR = ER * (1.075 if hi else 1.16); lids = []
    for s in (1, -1): lids += tf(tf(lid(LR, q, "tint2"), Y(180)) + ([tube([(LR * 1.0 * C(rad(8)) * C(a), LR * S(rad(8)), LR * C(rad(8)) * S(a)) for a in np.linspace(rad(33), rad(147), 7)], 0.024, 3, "berry", ("berry", "berry")).tf(Y(180) @ X(38)).tf(None)] if hi else []), None, (s * EX, 0, 0))
    hk = [Node(nm("lids"), lids, (0, EY, EZ))]
    for s, k in ((1, 1), (-1, 2)):
        F_ = np.diag([s, 1.0, 1.0]); lo, up = feather(0.0, 0.52 if hi else 1.0, q), feather(0.50, 1.0, q); p = STEM(0.50); hk.append(Node(nm("horn-%d" % k), tf(lo, F_), (s * 0.28, 0.62, 0.06), [Node(nm("horntip-%d" % k), tf(up, F_), (s * p[0], p[1], p[2] + 0.012))] if hi else []))
    kids.append(Node(nm("head"), hd, (0, 0.22, 1.72), hk))
    # the tail end: plump, a ring of plush, a lamp at the end like a firefly
    b = lathe([(0.56, 0.28), (0.80, -0.06), (0.84, -0.40), (0.76, -0.76), (0.58, -1.08), (0.36, -1.30), (0.20, -1.36)] if hi else [(0.56, 0.28), (0.84, -0.30), (0.62, -1.02), (0.2, -1.36)], n, ["tint2", "tint2", "belly", "tint2", "berry", "berry"] if hi else ["tint2", "tint2", "berry"], [.7, .9, 1, 1, 1, .95, .9] if hi else [.7, 1, 1, .9], 75)
    fur = [puff((0.52 * C(a), 0.50 * S(a), -0.16), (C(a), S(a), -0.95), 0.66, 0.62, "cream", 2) for a in ring(8)] if hi else []
    kids.append(Node(nm("tail"), [b.tf(X(90)), *fur], (0, -0.08, -1.08), [Node(nm("lamp"), [ball(0.27, 10 if hi else 6, "lamp", rows=5 if hi else 3, ao=[1] * (6 if hi else 4))], (0, 0, -1.44))]))
    # two wings on each side: the front one with a tip that bends, the back one with a long tail in two parts
    XS = 1.72; FM, HM = (1.12, 0.12), (1.22, 0.0)
    for s, k in ((1, 1), (-1, 2)):
        M = np.diag([s, 1.0, 1.0]); m = lambda g: tf(g, M); P = lambda x, y, z: (s * x, y, z)
        W_ = [p.copy() for p in flatten(tf(wing(3.10, 2.25, q, 0.55, FM), Z(3)))]; inner = [clip(p, XS, -1) for p in W_]; outer = [clip(p, XS - 0.07, 1).tf(None, (-XS, -XS * S(rad(3)), 0)).warp(lambda p: (p[0], p[1] * 0.93, p[2] * 0.985)) for p in W_]; ok = lambda g: [p for p in g if p.F]
        kids.append(Node(nm("wing-%d" % k), m(ok(inner) if hi else W_), P(0.76, 0.28, 0.40), ([Node(nm("wingtip-%d" % k), m(ok(outer)), P(XS, XS * S(rad(3)), 0))] if hi else []) + [Node(nm("moon-%d" % k), m(tf(lit(FM, q), Z(3))), O)]))
        kids.append(Node(nm("hind-%d" % k), m(tf(wing(2.30, 2.05, q, 0.0, HM, ((0.0, 0.62),)), Z(2))), P(0.80, 0.13, -0.34), [Node(nm("moon-%d" % (k + 2)), m(tf(lit(HM, q), Z(2))), O), Node(nm("ribbon-%d" % k), m([tail_piece(1.25, 0.66, 0.30, q)] + ([] if hi else tf([paddle_(q)], None, (0, 0.012, -1.18)))), P(1.62, 0.07, -0.42), [Node(nm("ribbontip-%d" % k), m([paddle_(q)]), (0, 0.012, -1.18))] if hi else [])]))
    # both arms with mittens (hug)
    kids.append(Node(nm("arms"), [f for s in (1, -1) for f in tf([tube([(0, 0, 0), (0.17, -0.24, 0.12), (0.10, -0.46, 0.30)], [0.15, 0.13, 0.12], 7 if hi else 4, "tint2"), ball(0.21, 8 if hi else 6, "cream", rows=4 if hi else 3).tf(t=(0.08, -0.55, 0.37))], np.diag([s, 1.0, 1.0]), (s * 0.50, 0, 0))], (0, -0.40, 0.86)))
    # short fat legs with boots: the front pair, the back pair
    kids.append(Node(nm("legs"), [f for z in (0.45, -0.45) for s in (1, -1) for f in (lathe([(0, -0.62), (0.17, -0.58), (0.20, -0.10), (0.14, 0.10)], 8 if hi else 5, "tint2", [.7, .8, .8, .7], 80).tf(t=(s * 0.50, 0, z)), ball(0.26, 9 if hi else 6, "berry", (1, 0.72, 1.28), 4 if hi else 3).tf(t=(s * 0.52, -0.613, 0.08 + z)))], (0, -0.45, -0.15)))
    # wheel (left and right) and lever (up and down): the measures of `wheel` and `lever` in shared/future/models/touch.glb, so the numbers of the hands fit
    fl = 0.60; body += [tube([(0.44, fl - 0.1, 0.36), (0.44, fl + 0.62, 0.20)], 0.055, 6 if hi else 4, "metal"), lathe([(0.13, 0), (0.10, 0.10), (0, 0.12)], 8 if hi else 5, "berry", 1, 60).tf(t=(-0.44, fl - 0.04, 0.46))]
    wl = [torus(0.275, 0.040, "use", 16 if hi else 9, 6 if hi else 4)] + ([lathe([(0, 0.05), (0.09, 0.03), (0.09, -0.03), (0, -0.05)], 8, "metal").tf(X(90))] + [tube([(0.08 * C(a), 0.08 * S(a), 0), (0.25 * C(a), 0.25 * S(a), 0)], 0.022, 4, "metal") for a in (rad(90), rad(210), rad(330))] if hi else [])
    kids.append(Node(nm("wheel"), wl, (0.44, fl + 0.80, 0.10))); B.TURN[nm("wheel")] = ("x", 25)
    lv = [tube([(0, 0.0, 0), (0, 0.72, 0)], 0.036, 6 if hi else 4, "metal"), tube([(-0.27, 0.74, 0), (0.27, 0.74, 0)], 0.040, 6 if hi else 4, "use", ("use", "use"))]; kids.append(Node(nm("lever"), lv, (-0.44, fl + 0.06, 0.46)))
    return Node(nm(), body, O, kids)
for f in ("moth", "moth-far"):
    for k, g in ((1, -1), (2, 1)): B.TURN[f + "-wing-%d" % k], B.TURN[f + "-hind-%d" % k], B.TURN[f + "-ribbon-%d" % k] = g * 14, g * -34, g * 34
thing("moth", moth)
