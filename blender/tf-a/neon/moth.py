"""the glider for two: a big soft moth that loves light. Looks to +z, y = 0 is the middle of its body, feet 1.25 m below. Mint wings with a berry rim, apricot fur, dark saddle: the two white ones stand out on it"""
from neon_lib import *

def petal(L_, W, q=2, n=16, lead=0.0):
    """outline of a wing leaf that grows along +x from 0: broad near the body too, round outside. lead = how far its front corner reaches out (the pointed front wing of a moth)"""
    n = n if q == 2 else 10; P = []
    for i in range(n):
        a = 2 * PI * (i + (0 if q == 2 else 0)) / n; x = L_ * (0.5 - 0.5 * C(a)); w = W * 0.5 * (0.34 + 0.66 * sm(0, 0.60, x / L_)); z = w * S(a) * abs(S(a)) ** -0.25 if abs(S(a)) > 1e-9 else 0; k = x / L_; P.append((x + lead * 0.5 * k * k * max(0, S(a)), z + lead * k ** 1.5 * (0.5 + 0.5 * S(a))))
    return np.array(P)
def moon(R, w, y, mat="tone", n=8):
    """a crescent that lies flat"""
    a = np.linspace(rad(-118), rad(118), n + 1); o = [(R * C(t), R * S(t)) for t in a]; i = [(R * 0.62 * C(t) - w * 0.15 + R * 0.30 * 0, R * 0.80 * S(t)) for t in a[1:-1]][::-1]; s = Part(30); return s.cap(s.add(flat(np.array(o + i), y)), mat, True).out() if False else _moon(o, i, y, mat)
def _moon(o, i, y, mat):
    s = Part(30); O_ = s.add([(x, y, z) for x, z in o]); I_ = s.add([(x, y, z) for x, z in i][::-1]); n = len(o)
    F = [[O_[0], O_[1], I_[0]], [O_[n - 2], O_[n - 1], I_[-1]]] + [[O_[k], O_[k + 1], I_[k], I_[k - 1]] for k in range(1, n - 2)]
    for f in F:
        P = np.array([s.V[k] for k in f]); s.face(f if newell(P)[1] > 0 else f[::-1], mat, [(0, .5)] * len(f))
    return s

def leaf(L_, W, ang, y, q, mark=True, rim="berry", lead=0.0):
    P = petal(L_, W, q, lead=lead); g = [plate(P, 0.05, "tint", rim, "deep", "mint" if q == 2 else None, 0.03, inset=0.13)]
    if q == 2: g += [tube([(0.10, 0.055, 0), (L_ * 0.5, 0.075, 0), (L_ * 0.80, 0.055, 0)], [0.05, 0.035, 0.012], 4, rim)]
    if mark and q == 2: g += [moon(0.38, 0.28, 0.062, 'road').tf(Y(200), (L_ * 0.66, 0.0, 0.0))]
    return tf(g, Z(3) @ Y(-ang), (0, y, 0))
def lit(L_, y, q): return tf([moon(0.42, 0.31, 0.080, 'lamp', 8 if q == 2 else 4).tf(Y(200), (L_ * 0.66 - 0.005, 0.0, 0.0))], Z(3), (0, y, 0))      # the moon of a wing, shining: one for every right word
def horn(q):
    """a feather of the moth: stem and comb, grows along +y from 0, bends outwards (+x)"""
    n = 9 if q == 2 else 4; b = lambda t: np.array([0.62 * t * t + 0.06 * t, 1.34 * t - 0.20 * t * t, -0.22 * t]); g = [tube([b(t) for t in (np.linspace(0, 1, 6) if q == 2 else (0, 0.2))], np.linspace(0.055, 0.018, 6) if q == 2 else 0.05, 4, "berry", (None, "berry"))]
    if q == 2:
        for i in range(n):
            t = 0.16 + 0.80 * i / (n - 1); l = 0.40 * S(PI * (0.16 + 0.80 * t)) + 0.05; d = b(min(1, t + .02)) - b(t - .02); d /= np.linalg.norm(d); sd = np.array([d[1], -d[0], 0]); sd /= np.linalg.norm(sd)
            for s in (1, -1): g.append(tuft(b(t) + np.array([0, 0, 0.012 * s + 0.006 * (i % 2)]), sd * s + d * 0.75, l, 0.13, "tint2", (0, 0, 1), (0.9, 1.08)))
    else:      # one flat leaf
        d = b(0.95) - b(0.15); P = np.array([(0, 0), (0.20, 0.35), (0.17, 0.75), (0, 1.0), (-0.17, 0.75), (-0.20, 0.35)]); sd = np.array([d[1], -d[0], 0]) / np.linalg.norm(d[:2]); s = Part(30); I = [s.add([b(0.15 + 0.8 * y) + sd * x + np.array([0, 0, z]) for x, y in P]) for z in (-0.03, 0.03)]; s.strip(I[0], I[1], "tint2"); s.cap(I[0], "tint2", True); s.cap(I[1], "tint2"); g.append(s.heal())
    return g
def ribbon(l, w0, w1, q, mats=("tint", "berry")):
    """one third of the long tail of a wing, along -z from 0"""
    P = np.array([(-w0 / 2, 0.03), (w0 / 2, 0.03), (w1 / 2, -l), (-w1 / 2, -l)]) ; return plate(P[::-1], 0.03, mats[0], mats[1], "deep", None, 0.02)
def spoon(q): a = np.linspace(0, 2 * PI, 12 if q == 2 else 7, endpoint=False); P = np.stack([0.32 * np.cos(a), -0.50 + 0.55 * np.sin(a)], 1); return [plate(P, 0.035, "tint", "berry", "deep", "mint" if q == 2 else None, 0.025, inset=0.09)]

def moth(q, nm):
    n = 16 if q == 2 else 9; F = lambda z: -0.0 + z
    # the body: flat on top (saddle), fat below
    chest = ball(1, n, "tint2", (1.02, 0.80, 1.32), 8 if q == 2 else 5, ao=None); chest.warp(lambda p: (p[0], p[1] if p[1] < 0.44 else 0.44 + (p[1] - 0.44) * 0.12, p[2]))
    pad = plate(rrect(1.80, 1.70, 0.55, 4 if q == 2 else 2), 0.06, "deep", "berry", "berry", None, 0.04, y=0.54); body = [chest, tf(pad, None, (0, 0, -0.14))]
    if q == 2: body += [tf(plate(rrect(0.62, 0.66, 0.26, 3), 0.03, "road", "berry", "berry", None, 0.02), None, (s * 0.44, 0.60, -0.14)) for s in (1, -1)]                      # where they stand, two soft mats
    body.append(tube([(0.86, 0.50, -0.30), (0.92, 0.92, -0.62), (0.72, 1.14, -0.88), (0.26, 1.20, -0.98), (-0.26, 1.20, -0.98), (-0.72, 1.14, -0.88), (-0.92, 0.92, -0.62), (-0.86, 0.50, -0.30)], 0.085, 6 if q == 2 else 4, "berry"))      # a soft rail behind them
    # the collar: three rows of locks
    if q == 2:
        for k, (z, r, l, m) in enumerate(((0.98, 0.98, 0.86, 14), (1.16, 0.84, 0.84, 13), (1.34, 0.66, 0.70, 11))):
            for i in range(m):
                a = 2 * PI * (i + 0.5 * (k % 2)) / m; u = np.array([C(a), S(a) * 0.92, 0]); body.append(tuft(np.array([0, 0.08, z]) + u * r * 0.80, u * 0.80 + np.array([0, 0, -0.52 + 0.16 * k]), l * (0.66 if 0.2 < a / PI < 0.8 else 1), 0.50, "cream" if k == 1 else "tint2", u))
    else:
        for i in range(7): a = 2 * PI * i / 7; u = np.array([C(a), S(a) * 0.92, 0]); body.append(tuft(np.array([0, 0.08, 1.12]) + u * 0.6, u * 0.8 + np.array([0, 0, -0.42]), 0.75, 0.8, "cream", u))
    kids = []
    # the head
    hd = [ball(0.80, n, "tint2", (1.04, 0.94, 0.92), 7 if q == 2 else 4)]; hk = []
    if q == 2:
        hd += [tube([(0.30 * C(a), -0.30 + 0.16 * S(a), 0.70 - 0.02 * abs(C(a)) ** 2) for a in np.linspace(rad(200), rad(340), 7)], 0.028, 4, "deep", ("deep", "deep")), *[ball(0.15, 8, "rose", (1, 0.75, 0.4), 4).tf(Y(s * 38) , (s * 0.50, -0.26, 0.56)) for s in (1, -1)]]
        hd += [tuft((x, 0.62, 0.30 + z), (x * 1.2, 1, 0.45 + z), 0.40, 0.26, "cream", (0, 0, 1)) for x, z in ((0, 0.06), (0.17, 0), (-0.17, 0))]
    for s, k in ((1, 1), (-1, 2)):
        r = 0.40; hk.append(Node(nm("eye-%d" % k), tf(eye(r, q, (0, 0)), Y(s * 34) @ X(-8)), (s * 0.50, 0.16, 0.44))); lp = lid(r * 1.09, q, "berry"); hk.append(Node(nm("lid-%d" % k), tf(lp, Y(180)), (s * 0.50, 0.16, 0.44)))
        h = tf(horn(q)); hk.append(Node(nm("horn-%d" % k), tf(h, np.diag([s, 1, 1]) if s < 0 else None), (s * 0.30, 0.60, 0.08)))
    kids.append(Node(nm("head"), hd, (0, 0.22, 1.72), hk))
    # the tail end: two parts, stripes, a small jet
    b1 = lathe([(0.60, 0.25), (0.80, -0.10), (0.82, -0.36), (0.74, -0.62), (0.40, -0.70)], n, ["tint2", "tint2", "tint2", "tint2"], [.7, .9, 1, .95, .7], 70); b2 = lathe([(0.40, 0.14), (0.64, 0.0), (0.60, -0.26), (0.50, -0.48), (0.30, -0.76), (0.20, -0.80), (0.14, -0.70), (0, -0.68)] if q == 2 else [(0.40, 0.14), (0.64, 0), (0.50, -0.48), (0.24, -0.78), (0, -0.74)], n, ["tint2", "tint2", "berry", "berry", "metal", "dark", "tone"] if q == 2 else ["tint2", "berry", "berry", "tone"], 1, 70)
    fur = [] if q < 2 else [tuft((0.66 * C(a), 0.62 * S(a), -0.42), (C(a) * 0.55, S(a) * 0.55, -1), 0.52, 0.42, "cream", (C(a), S(a), 0)) for a in np.linspace(0, 2 * PI, 12, endpoint=False)]
    kids.append(Node(nm("tail-1"), [b1.tf(X(90) @ Y(0)), *fur], (0, -0.08, -1.08), [Node(nm("tail-2"), [b2.tf(X(90))], (0, 0, -0.62))]))
    # wings: three leaves on each side, the last one with a long tail in three parts
    for s, k in ((1, 1), (-1, 2)):
        M = np.diag([s, 1.0, 1.0]); m = lambda g: tf(g, M); at = lambda x, y, z: (s * x, y, z)
        hind = Node(nm("wing-%d-3" % k), m(leaf(2.10, 1.80, 0, 0, q, False)), at(0.80, 0.12, -0.42), [Node(nm("ribbon-%d-1" % k), m([ribbon(1.05, 0.62, 0.34, q)]), at(1.62, 0.06, -0.30), [Node(nm("ribbon-%d-2" % k), m([ribbon(1.0, 0.34, 0.24, q)]), (0, 0.013, -1.02), [Node(nm("ribbon-%d-3" % k), m(spoon(q)), (0, 0.013, -0.98))])])])
        kids += [Node(nm("wing-%d-1" % k), m(leaf(2.75, 1.90, 0, 0, q, lead=0.45)), at(0.78, 0.30, 0.42), [Node(nm('moon-%d' % k), m(lit(2.75, 0, q)), O)]), Node(nm("wing-%d-2" % k), m(leaf(2.55, 1.86, 0, 0, q)), at(0.82, 0.21, 0.02), [Node(nm('moon-%d' % (k + 2)), m(lit(2.55, 0, q)), O)]), hind]
        # arms with mittens (hug, wave) and short legs
        arm = [tube([(0, 0, 0), (0.16, -0.26, 0.10), (0.10, -0.52, 0.26)], [0.10, 0.09, 0.08], 6 if q == 2 else 4, "berry"), ball(0.17, 8 if q == 2 else 6, "cream", (1, 1, 1), 4 if q == 2 else 3).tf(t=(0.09, -0.60, 0.31))]
        kids.append(Node(nm("arm-%d" % k), m(arm), at(0.46, -0.52, 0.86)))
        for z in (0.1, -0.62): body += m([tube([(0.50, -0.55, z), (0.72, -0.82, z), (0.62, -1.06, z + 0.03)], [0.10, 0.08, 0.07], 6 if q == 2 else 4, "berry"), ball(0.17, 8 if q == 2 else 5, "cream", (1, 0.75, 1.25), 4 if q == 2 else 2).tf(t=(0.62, -1.12, z + 0.08))])
    # wheel (left and right) and lever (up and down): the measures of `wheel` and `lever` in shared/future/models/touch.glb, so the numbers of the hands fit
    fl = 0.60; body += [tube([(0.44, fl - 0.1, 0.36), (0.44, fl + 0.62, 0.20)], 0.055, 6 if q == 2 else 4, "metal"), lathe([(0.13, 0), (0.10, 0.10), (0, 0.12)], 8 if q == 2 else 5, "berry", 1, 60).tf(t=(-0.44, fl - 0.04, 0.46))]
    wl = [torus(0.275, 0.040, "use", 16 if q == 2 else 9, 6 if q == 2 else 4)] + ([lathe([(0, 0.05), (0.09, 0.03), (0.09, -0.03), (0, -0.05)], 8, "metal").tf(X(90))] + [tube([(0.08 * C(a), 0.08 * S(a), 0), (0.25 * C(a), 0.25 * S(a), 0)], 0.022, 4, "metal") for a in (rad(90), rad(210), rad(330))] if q == 2 else [])
    kids.append(Node(nm("wheel"), wl, (0.44, fl + 0.80, 0.10))); B.TURN[nm("wheel")] = ("x", 25)
    lv = [tube([(0, 0.0, 0), (0, 0.72, 0)], 0.036, 6 if q == 2 else 4, "metal"), tube([(-0.27, 0.74, 0), (0.27, 0.74, 0)], 0.040, 6 if q == 2 else 4, "use", ("use", "use"))]; kids.append(Node(nm("lever"), lv, (-0.44, fl + 0.06, 0.46)))
    return Node(nm(), body, O, kids)
for k, a1, a2, a3 in ((1, 12, -18, -50), (2, 12, -18, -50)):
    for f in ("moth", "moth-far"):
        sg = -1 if k == 1 else 1; B.TURN[f + "-wing-%d-1" % k], B.TURN[f + "-wing-%d-2" % k], B.TURN[f + "-wing-%d-3" % k] = sg * a1, sg * a2, sg * a3; B.TURN[f + "-ribbon-%d-1" % k] = -sg * a3
thing("moth", moth)
