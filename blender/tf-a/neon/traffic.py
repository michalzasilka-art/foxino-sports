"""flying traffic: round friendly things with lamps as eyes. All look to +z, y = 0 is the middle of the body, they float (pads of light below). The roofs of `bus` and `lorry` can be walked on"""
from neon_lib import *

def hull(S_, mats, q, soft=60, k=None):
    """a body out of rounded cuts across z: S_ = [(z, width, height, y of the middle, radius)], mats per step"""
    k = k or (3 if q == 2 else 1); s = Part(soft); R = [front(rrect(w, h, min(r, w / 2 - .02, h / 2 - .02), k) + np.array([0, y]), z) for z, w, h, y, r in S_]; e = (mats, mats) if isinstance(mats, str) else (mats[0], mats[-1]); s.loft(R, mats, 1, e); return s.out().paint(lambda p: 0.74 + 0.26 * sm(-1.6, 0.1, p[1]))
def pads(P, q, r=0.42): return [(lathe([(r * 0.55, 0.10), (r, 0.04), (r * 0.9, -0.12), (0, -0.14)], 10, ["metal", "dark", "lilac"], 1, 60) if q == 2 else lathe([(0, 0.08), (r, 0), (0, -0.14)], 4, "dark", 1, 60)).tf(t=p) for p in P]
def hood(r, mat): return tf([ball(r * 1.22, 5, mat, rows=2, lo=8, hi=90, ao=1).tf(X(38))], Y(180))      # the lid of the light form
def eyes(nm, P, r, q, look=(0, 0), mat="tint"):
    """lamps that look to +z, each with its lid: rotation.x of the lid +80 = shut, +34 = half, -12 = wide"""
    K_ = []
    if q == 1:      # light form: rim, eye, pupil in one
        for k, (x, y, z) in enumerate(P, 1): K_ += [Node(nm("eye-%d" % k), [lathe([(0, r), (r * 0.60, r * 0.76), (r * 0.98, r * 0.20), (r * 1.20, 0)], 6, ["dark", "eye", "cream"], 1, 75).tf(X(90), (x, y, z))]), Node(nm("lid-%d" % k), hood(r, mat), (x, y, z))]
        return K_
    for k, (x, y, z) in enumerate(P, 1): K_ += [Node(nm("eye-%d" % k), tf([lathe([(r * 1.16, -r * .5), (r * 1.20, 0.02), (r * 1.02, 0.08)], 12 if q == 2 else 7, [mat, "cream"], 1, 60).tf(X(90))] + eye(r, q, look)), (x, y, z)), Node(nm("lid-%d" % k), tf(lid(r * 1.13, q, mat), Y(180)), (x, y, z))]
    return K_
def smile(w, h, z, y, q, mat="deep", r=0.05): return [tube([(w * C(a), y + h * S(a), z) for a in np.linspace(rad(200), rad(340), 7 if q == 2 else 3)], r, 4 if q == 2 else 3, mat, (mat, mat))]
def mirrors(nm, x, y, z, r, q, arm):
    """the back is alive too: two round mirrors on arms, in each one sees an eye that looks back at whoever flies behind (-z). arm = where the arm starts (x, y, z). Gives (parts of the body, [node `lid-3`: both lids, x -80 = shut, -12 = awake])"""
    b = []; l = []
    for s in (1, -1):
        M = Y(180 + s * 10); b += [tube([(s * arm[0], arm[1], arm[2]), (s * x, y, z + r * 0.25)], r * 0.17, 4 if q == 2 else 3, "cream")]
        if q == 2: b += tf([lathe([(0, -r * 0.42), (r * 1.10, -r * 0.30), (r * 1.26, 0.02), (r * 1.04, r * 0.10)], 9, ["tint", "tint", "cream"], 1, 60).tf(X(90)), lathe([(0, r * 0.60), (r * 0.36, r * 0.56), (r * 0.66, r * 0.40), (r * 1.04, r * 0.02)], 9, ["dark", "eye", "cream"], 1, 75).tf(X(90)), lathe([(0, r * 0.68), (r * 0.13, r * 0.57)], 5, "tone", 1, 80).tf(X(90) @ X(-14) @ Z(14))], M, (s * x, y, z))
        else: b += tf([lathe([(0, r * 0.56), (r * 0.60, r * 0.42), (r * 1.22, 0), (0, -r * 0.42)], 6, ["dark", "eye", "tint"], 1, 50).tf(X(90))], M, (s * x, y, z))
        if q == 2: l += tf(lid(r * 1.14, 2, "tint"), None, (s * x, 0, 0))
    return b, ([Node(nm("lid-3"), l, (0, y, z))] if l else [])
def pane(w, h, r, x, y, z):      # a window for the light form: one flat face on the side x
    P = rrect(w, h, r, 1); k = 1 if x > 0 else -1; s = Part(20); I = [int(i) for i in s.add([(x, y + b, z + a) for a, b in P])]; Q = np.array([s.V[i] for i in I]); s.face(I if newell(Q)[0] * k > 0 else I[::-1], "dark"); return s
def cheeks(x, y, z, r, q): return [f for s in (1, -1) for f in [lathe([(r, 0), (r * 0.72, r * 0.34), (0, r * 0.44)] if q == 2 else [(r, 0), (0, r * 0.44)], 9 if q == 2 else 5, "rose", 1, 75).tf(X(-90), (s * x, y, z))]]      # rear lamps, round and rosy
def trumpet(q): return [(lathe([(0.10, 0), (0.07, 0.30), (0.12, 0.42), (0.26, 0.54), (0.20, 0.52), (0, 0.40)], 10, ["cream", "cream", "cream", "deep", "deep"], 1, 60) if q == 2 else lathe([(0.09, 0), (0.26, 0.54), (0, 0.44)], 4, ["cream", "deep"], 1, 60)).tf(X(90))]
def dots(P, r): return [lathe([(0, r), (r * 0.62, r * 0.72), (r, 0)], 5, ["dark", "eye"], 1, 80).tf(X(90), p) for p in P]      # eyes for the light form

def car(q, nm):      # a drop with a glass roof, 3.5 m
    b = [hull([(-1.72, 0.9, 0.55, -.05, .25), (-1.45, 1.6, 1.0, -.05, .45), (-0.4, 2.0, 1.20, -.05, .5), (0.75, 2.0, 1.15, -.08, .5), (1.45, 1.66, 0.92, -.14, .42), (1.74, 1.0, 0.5, -.2, .22)] if q == 2 else [(-1.6, 1.3, 0.7, -.05, .3), (-0.3, 2, 1.2, -.05, .5), (1.6, 1.3, .7, -.14, .3)], "tint", q), ball(1, 12 if q == 2 else 7, "dark", (0.80, 0.62, 1.02), 4 if q == 2 else 2, 0, 90, 1).tf(t=(0, 0.46 if q == 2 else 0.36, -0.28))]
    if q == 2: b += [tube([(0, 0.46 + 0.63 * C(a), -0.28 + 1.03 * S(a)) for a in np.linspace(rad(-88), rad(88), 7)], 0.05, 4, "cream")]
    b += pads([(s * 0.86, -0.62, z) for s in (1, -1) for z in (0.85, -0.85)], q) + (smile(0.40, 0.17, 1.755, -0.11, q) if q == 2 else smile(0.42, 0.22, 1.615, -0.12, q)) + smile(0.30, 0.16, -1.74 if q == 2 else -1.615, -0.02, q) + cheeks(0.52, 0.08, -1.60, 0.19, q); mb, ml = mirrors(nm, 1.30, 0.66, 0.50, 0.27, q, (0.80, 0.34, 0.62)); return Node(nm(), b + mb, O, eyes(nm, [(s * 0.58, 0.20, 1.34) for s in (1, -1)], 0.30, q) + ml + [Node(nm("horn"), trumpet(q), (0, 1.02, -0.1))])
def bus(q, nm):      # 9 m long, flat roof 1.62 over the middle, 3.2 x 8.4 m to walk on
    b = [hull([(-4.5, 2.4, 2.0, 0, .5), (-4.2, 3.0, 2.7, 0, .7), (3.8, 3.0, 2.7, 0, .7), (4.4, 2.5, 2.2, -.1, .6), (4.6, 1.6, 1.3, -.2, .4)] if q == 2 else [(-4.5, 2.6, 2.3, 0, .6), (4.0, 3.0, 2.7, 0, .7), (4.6, 1.9, 1.6, -.2, .5)], "tint", q), plate(rrect(3.24, 8.4, 0.7, 3 if q == 2 else 1), 0.12, "road", "berry", "berry", "tone" if q == 2 else None, 0.05, y=1.50, inset=0.14).tf(t=(0, 0, -0.2))]
    for s in (1, -1):
        if q < 2: b.append(pane(7.0, 0.92, 0.42, s * 1.515, 0.42, -0.3)); continue
        w = plate(rrect(7.0, 0.92, 0.42, 3), 0.05, "dark", "cream", "cream", None, 0.05); b.append(w.tf(np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float) if False else Z(-90 * s) @ Y(90), (s * 1.50, 0.42, -0.3)))
        if q == 2: b += [ball(0.26, 7, "lamp", (0.4, 1, 1), 4).tf(t=(s * 1.53, 0.42, z)) for z in (-3.0, -1.4, 0.2, 1.8)]
    if q == 2: b += [hull([(4.36, 2.2, 0.62, 0.72, .25), (4.52, 1.9, 0.5, 0.70, .2)], "dark", 2)]
    b += pads([(s * 1.15, -1.36, z) for s in (1, -1) for z in (3, 0, -3)], q, 0.55) + smile(0.62, 0.28, 4.62, -0.28, q, r=0.06) + smile(0.50, 0.26, -4.52, -0.22, q, r=0.06) + cheeks(0.88, -0.10, -4.48, 0.27, q); mb, ml = mirrors(nm, 2.02, 1.05, 3.9, 0.40, q, (1.45, 0.75, 4.05)); return Node(nm(), b + mb, O, eyes(nm, [(s * 0.86, 0.10, 4.34) for s in (1, -1)], 0.36, q) + ml + [Node(nm("horn"), [p.tf(k=1.3) for p in trumpet(q)], (0.95, 1.80, 3.4))])
def lorry(q, nm):    # cab and a tray with a fat cushion: one jumps on it and flies up
    b = [hull([(1.0, 2.6, 2.3, .15, .5), (1.3, 2.9, 2.7, .15, .7), (2.7, 2.9, 2.6, .1, .7), (3.2, 2.4, 2.0, -.05, .6)] if q == 2 else [(1.0, 2.8, 2.5, .15, .6), (3.2, 2.5, 2.1, 0, .6)], "tint", q), hull([(-3.7, 3.0, 0.5, -.75, .2), (-3.55, 3.2, 0.7, -.75, .25), (1.05, 3.2, 0.7, -.75, .25)] if q == 2 else [(-3.7, 3.1, 0.7, -.75, .25), (1.05, 3.2, 0.7, -.75, .25)], "cream", q), hull([(3.10, 2.1, 0.8, .55, .3), (3.26, 1.8, 0.62, .52, .25)], "dark", q)]
    b += pads([(s * 1.2, -1.14, z) for s in (1, -1) for z in (2.2, -0.6, -3.0)], q, 0.5) + smile(0.55, 0.26, 3.24, -0.38, q, r=0.06) + smile(0.40, 0.14, -3.73, -0.66, q, "deep", 0.05) + cheeks(1.05, -0.74, -3.66, 0.18, q); mb, ml = mirrors(nm, 1.95, 0.95, 2.35, 0.36, q, (1.36, 0.62, 2.5)); b += mb
    c = lathe([(0, -0.36), (1.30, -0.34), (1.62, 0), (1.36, 0.36), (0.5, 0.50), (0, 0.46)], 16, ["berry", "berry", "berry", "tint2", "tint2"], [.7, .7, .9, 1, 1, .95], 80) if q == 2 else lathe([(1.30, -0.34), (1.62, 0), (1.36, 0.36), (0, 0.50)], 8, ["berry", "berry", "tint2"], [.7, .9, 1, 1], 80); cu = [c.tf(k=(1, 1, 1.32))] + ([tf(torus(1.60, 0.07, "cream", 20, 5, "y"), None, O, (1, 1, 1.32)), ball(0.16, 8, "cream", (1, .5, 1), 3).tf(t=(0, 0.48, 0))] if q == 2 else [])
    return Node(nm(), b, O, eyes(nm, [(s * 0.78, 0.0, 3.02) for s in (1, -1)], 0.34, q) + ml + [Node(nm("cushion"), cu, (0, -0.06, -1.30)), Node(nm("horn"), [p.tf(k=1.2) for p in trumpet(q)], (0.8, 1.62, 1.9))])
def snail(q, nm):    # the slow one: a house on its back, eyes on stalks
    n = 14 if q == 2 else 8; b = [hull([(-2.2, 0.5, 0.2, -.75, .08), (-1.4, 1.5, 0.5, -.65, .22), (0.6, 1.8, 0.75, -.55, .3), (1.5, 1.35, 1.2, -.25, .5), (2.0, 1.2, 1.2, .1, .5), (2.4, 0.7, 0.7, .15, .3)] if q == 2 else [(-2.2, .7, .3, -.7, .1), (0.6, 1.8, .75, -.55, .3), (1.7, 1.3, 1.2, 0, .5), (2.4, .8, .8, .15, .3)], "tint2", q)]
    P = []; m = 22 if q == 2 else 9
    for i in range(m + 1): t = i / m; a = rad(-100 + 760 * t); r = 1.18 * (1 - t) ** 0.8 + 0.10; P.append((0, 0.62 + r * S(a) * 0.95, -0.55 - r * C(a) * 0.95))
    R_ = [0.62 * (1 - 0.86 * (i / m)) * (0.55 + 0.45 * min(1, i / 3)) for i in range(m + 1)]; sh = tube(P, R_, 8 if q == 2 else 5, "tint", ("tint", "tint"), up=(1, 0, 0), soft=70); sh.warp(lambda p: (p[0] * 1.45, p[1], p[2])); b += [sh, ball(1.0, n if q == 2 else 7, "tint", (0.92, 1.12, 1.12), 6 if q == 2 else 3).tf(t=(0, 0.62, -0.55))]
    if q == 2: b += [plate(rrect(0.5, 0.62, 0.25, 3), 0.05, "lamp", "cream", "cream", None, 0.03).tf(Z(-90 * s) @ Y(90), (s * 0.90, 0.62, -0.55)) for s in (1, -1)] + [lathe([(0.16, 0), (0.16, 0.5), (0.24, 0.52), (0.24, 0.62), (0, 0.60)], 8, ["cream", "berry", "berry", "dark"], 1, 40).tf(t=(0, 1.68, -0.9))]
    b += pads([(s * 0.7, -0.96, z) for s in (1, -1) for z in (0.5, -1.0)], q, 0.36) + smile(0.30, 0.16, 2.36, 0.10, q); mb, kids = mirrors(nm, 1.32, 1.35, -0.10, 0.29, q, (0.70, 1.10, -0.30)); b += mb
    for s, k in ((1, 1), (-1, 2)): kids.append(Node(nm("stalk-%d" % k), [tube([(0, 0, 0), (s * 0.06, 0.40, 0.04), (s * 0.12, 0.72, 0.10)], [0.12, 0.09, 0.09], 6 if q == 2 else 3, "tint2")] + tf(eye(0.27, q) if q == 2 else [ball(0.27, 6, "tint2", rows=3), *dots([(0, 0, 0.09)], 0.25)], None, (s * 0.14, 0.88, 0.12)), (s * 0.32, 0.60, 1.95), [Node(nm("lid-%d" % k), tf(lid(0.30, q, "tint2"), Y(180)) if q == 2 else hood(0.25, "tint2"), (s * 0.14, 0.88, 0.12))]))
    return Node(nm(), b, O, kids + [Node(nm("horn"), [p.tf(k=0.8) for p in trumpet(q)], (0, 1.9, 0.1))])
for n_, f in (("car", car), ("bus", bus), ("lorry", lorry), ("snail", snail)): thing(n_, f)
low("car", lambda: [hull([(-1.6, 1.3, 0.7, -.05, .3), (-0.3, 2, 1.2, -.05, .5), (1.6, 1.3, .7, -.14, .3)], "tint", 1), ball(1, 6, "dark", (0.76, 0.66, 0.98), 2, 0, 90, 1).tf(t=(0, 0.34, -0.28)), *dots([(s * 0.40, 0.14, 1.42) for s in (1, -1)], 0.30), *cheeks(0.42, 0.05, -1.58, 0.24, 1)])
low("bus", lambda: [hull([(-4.5, 2.8, 2.5, 0, .6), (4.5, 2.7, 2.3, -.05, .6)], "tint", 1), rbox(3.24, 0.2, 8.4, 0.08, "road").tf(t=(0, 1.51, -0.2)), *[rbox(0.06, 0.7, 6.4, 0.02, "dark").tf(t=(s * 1.42, 0.42, -0.3)) for s in (1, -1)], *dots([(s * 0.80, 0.10, 4.44) for s in (1, -1)], 0.40), *cheeks(0.88, -0.10, -4.48, 0.34, 1)])
low("lorry", lambda: [hull([(1.0, 2.8, 2.5, .15, .6), (3.2, 2.5, 2.1, 0, .6)], "tint", 1), rbox(3.1, 0.7, 4.8, 0.1, "cream").tf(t=(0, -0.75, -1.3)), lathe([(1.55, -0.40), (1.50, 0.30), (0, 0.44)], 8, ["berry", "tint2"], [.8, 1, 1], 80).tf(k=(1, 1, 1.32), t=(0, -0.06, -1.30)), *dots([(s * 0.74, 0.0, 3.14) for s in (1, -1)], 0.38)])
low("snail", lambda: [hull([(-2.2, .7, .3, -.7, .1), (0.6, 1.8, .75, -.55, .3), (1.7, 1.3, 1.2, 0, .5), (2.4, .8, .8, .15, .3)], "tint2", 1), ball(1.0, 8, "tint", (1.05, 1.30, 1.28), 4).tf(t=(0, 0.66, -0.55)), *[tube([(s * 0.32, 0.5, 1.95), (s * 0.44, 1.40, 2.07)], 0.10, 3, "tint2") for s in (1, -1)], *dots([(s * 0.46, 1.48, 2.02) for s in (1, -1)], 0.27)])
