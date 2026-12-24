"""what stands in the canyon: rocks, arches, houses that hang on the wall, pictures made of light. The wall itself is made by code (canyon.js) out of one line. y = 0 of the rocks is the height of the way"""
from neon_lib import *

def stack(H, seed, q, top="cap", mats=("tint", "deep"), seam="rose", soft=46):
    """a rock out of round layers: H = [(y0, y1, rx, rz)], each layer bulges, light in some of the seams. A layer with a fifth value is the foot: it gets thin downwards, back into the wall, like the foot of a balcony (so nothing looks out of the slope under the ledge)"""
    n = {2: 12, 1: 8, 0: 6}[q]; R = []; ms = []; ao = []
    for i, (y0, y1, rx, rz, *foot) in enumerate(H):
        P = blob(rx, rz, n, seed + i * 3, 0.13, 0.3 * i); h = y1 - y0; last = i == len(H) - 1
        if foot: m = y1 - foot[0]; rows_ = [(0.16, y0, 0.55), (0.56, m, 0.75), (0.93, y1 - foot[0] * 0.30, 0.95), (0.95, y1, 1.0)] if q == 2 else [(0.16, y0, 0.55), (0.56, m, 0.75), (0.95, y1, 1.0)] if q else [(0.20, y0, 0.6), (0.95, y1, 1.0)]
        elif q == 2: rows_ = [(0.90, y0, 0.62), (1.0, y0 + h * .28, 0.92), (1.0, y0 + h * .78, 1.0), (0.93, y1, 1.0)]
        elif q == 1: rows_ = [(0.92, y0, 0.65), (1.0, y0 + h * .5, 1.0), (0.93, y1, 1.0)]
        else: rows_ = [(0.96, y0, 0.7), (0.96, y1, 1.0)]
        for k, (f, y, g) in enumerate(rows_): R.append(flat(poly(P, f), y)); ao.append(g); ms.append(mats[i % len(mats)])
        ms[-1] = seam if i % 2 == 0 and not last and q == 2 else top
    s = Part(soft); s.loft(R, ms[:-1], ao, ("deep", top)); return s.out()
def rock(H, seed): return lambda q: [stack(H, seed, q)]
add("rock-1", rock([(-24, -12.5, 8.2, 7, 5.5), (-12.5, -3.5, 8.8, 7.4), (-3.5, 3.5, 6.6, 5.6), (3.5, 9.0, 7.0, 5.8)], 1), True)
add("rock-2", rock([(-20, -9, 8.0, 6.8, 5.5), (-9, 1.0, 9.8, 7.8), (1.0, 9.5, 7.6, 6.2), (9.5, 17, 8.2, 6.8), (17, 22, 5.6, 4.8)], 5), True)
add("rock-3", rock([(-13, -4, 5.4, 5.2, 4.2), (-4, 5, 4.4, 4.4), (5, 12, 5.0, 4.8), (12, 16, 7.2, 6.8)], 9), True)       # a mushroom: thin in the middle
add("shelf", lambda q: [stack([(-6.5, -3.2, 3.2, 2.8), (-3.2, -0.8, 5.6, 4.6), (-0.8, 0, 6.8, 5.6)] if q else [(-6.0, -0.8, 4.2, 3.6), (-0.8, 0, 6.8, 5.6)], 3, q, mats=("deep", "tint"), seam="cap")], True)      # a balcony for houses: middle at the wall, top y = 0
def arch(q):      # a gate of rock, 26 m wide inside, 17 m high over the way
    n = {2: 15, 1: 11, 0: 7}[q]; P = []; R_ = []
    for t in np.linspace(0, 1, n): a = rad(190 - 200 * t); P.append((17.2 * C(a), -6 + 25 * max(S(a), -.4) if S(a) > 0 else -6 + 60 * S(a), 1.6 * S(3 * a))); R_.append(4.4 + 1.1 * abs(C(a)) + 0.5 * S(5 * a))
    g = [tube(P, R_, {2: 9, 1: 7, 0: 5}[q], "tint", up=(0, 0, 1), soft=46)]
    if q == 2: g += [tube([(x * 0.90, y * 0.985 if y > 0 else y, z - 4.6 * 0.72) for x, y, z in P[2:-2]], 0.17, 5, "mint", ("mint", "mint"))]
    return g
add("arch", arch, True)
def house(q, nm=None, kind=0):
    """a round lantern house: hangs on its hook from y = 0, 4.2 m high; kind 1 = stands on a shelf"""
    n = 12 if q == 2 else (8 if q else 6); y = (lambda v: v) if kind else (lambda v: v - 4.9); pr = [(0.7, 0.0), (1.45, 0.25), (1.75, 1.1), (1.70, 2.1), (1.45, 2.75)]; b = [lathe([(r, y(h)) for r, h in pr] if q else [(1.2, y(0)), (1.7, y(1.4)), (1.45, y(2.75))], n, "belly", [.7, .85, 1, 1, .85] if q else [.75, 1, .9], 60)]
    rf = [(1.45, 2.62), (2.15, 2.60), (1.70, 3.25), (0.62, 3.95), (0.22, 4.25), (0, 4.3)] if q == 2 else [(2.1, 2.6), (0.62, 3.95), (0, 4.3)]; b.append(lathe([(r, y(h)) for r, h in rf], n, ["deep", "tint", "tint", "tint", "tint"] if q == 2 else "tint", 1, 50))
    if q == 2:
        for a in (0, 110, 250): b.append(tf([lathe([(0.52, 0), (0.52, 0.10), (0.42, 0.12), (0, 0.13)], 9, ["tint", "tint", "lamp"], 1, 50).tf(X(90))], Y(a + 180), (1.70 * S(rad(a + 180)), y(1.55), 1.70 * C(rad(a + 180)))))
        b.append(lathe([(1.0, y(0.30)), (0.9, y(-0.06)), (0, y(-0.08))], n, ["deep", "deep"], .8, 60))
        if not kind: b.append(torus(0.34, 0.07, "metal", 10, 5).tf(t=(0, -0.36, 0)))
    elif q == 1: b.append(lathe([(1.735, y(1.2)), (1.76, y(1.55)), (1.72, y(1.95))], n, "lamp", 1, 60))
    return b
add("house-1", lambda q: house(q, None, 1), True); add("house-2", lambda q: house(q, None, 0), True)
# pictures of light: a round frame that hangs from a beam, the picture looks to -z; the beam is 7 m wide, so it reaches the wall on both sides
def sign(draw):
    def f(q):
        g = draw(q); b = [tube([(-3.5, 2.8, 0.13), (3.5, 2.8, 0.13)], 0.14, (3, 4, 6)[q], "tint", ("tint", "tint")), *[tube([(x, 1.6, 0.13), (x, 2.75, 0.13)], 0.07, 4 if q == 2 else 3, "metal") for x in (1.1, -1.1) if q]]
        return g + ([torus(2.0, 0.13, "dark", 22, 5).tf(t=(0, 0, 0.12)), lathe([(1.94, 0.06), (1.94, 0.20), (0, 0.20)], 22, "deep", 1, 40).tf(X(90), (0, 0, 0)), lathe([(0, 0.06), (1.94, 0.06)], 22, "deep", 1, 40).tf(X(90))] if q == 2 else [lathe([(0, 0.02), (2.0, 0.02), (2.0, 0.24), (0, 0.24)], 10, "deep", 1, 40).tf(X(90))] if q else [lathe([(0, 0.02), (2.0, 0.02)], 8, "deep", 1, 40).flip().tf(X(90))]) + b
    return f
nt = lambda P, m, q, r=0.11, closed=False, z=0.0: tube([(-x, y, -0.10 - z) for x, y in P], r, 5 if q == 2 else 3, m, (None, None) if closed else (m, m), closed=closed, up=(0, 0, 1))
def s_moon(q): k = 9 if q == 2 else 5; o = [(1.25 * C(a) - .15, 1.25 * S(a)) for a in np.linspace(rad(60), rad(300), k)]; i = [(0.95 * C(a) + .32, 0.95 * S(a)) for a in np.linspace(rad(262), rad(98), k)]; return [nt(o + i, "tone", q, 0.11 if q == 2 else 0.08, closed=True)] + ([nt([(0.75 + .28 * C(a), 0.35 + .28 * S(a)) for a in np.linspace(0, 2 * PI, 5, endpoint=False)], "rose", q, 0.08, True)] if q == 2 else [])
def s_cup(q): return [nt([(-.85, .25), (-.7, -.75), (-.35, -1.05), (.35, -1.05), (.7, -.75), (.85, .25)], "rose", q, closed=True), nt([(.8, .1), (1.3, .0), (1.25, -.55), (.72, -.6)], "rose", q, z=-0.03)] + ([nt([(x, .55), (x + .16, .85), (x - .06, 1.12), (x + .1, 1.4)], "mint", q, 0.08) for x in (-.4, .3)] if q == 2 else [])
def s_note(q): return [nt([(-.55, -.85), (-.55, .95), (.65, 1.2), (.65, -.6)], "lilac", q)] + [nt([(x + .36 * C(a), y + .27 * S(a)) for a in np.linspace(0, 2 * PI, 8 if q == 2 else 5, endpoint=False)], "rose", q, closed=True, z=0.03) for x, y in ((-.88, -.88), (.32, -.62))]
def s_leaf(q): return [nt([(0, -1.2), (-.75, -.6), (-.85, .2), (-.3, .85), (0, 1.3), (.3, .85), (.85, .2), (.75, -.6)], "mint", q, closed=True)] + ([nt([(0, -1.5), (0, .7)], "mint", q, 0.07, z=0.02), nt([(-.45, .1), (0, -.35), (.45, .1)], "mint", q, 0.07, z=0.04)] if q == 2 else [])
def s_fish(q): return [nt([(-1.15, 0), (-.6, .55), (.1, .6), (.65, .1), (1.2, .6), (1.2, -.6), (.65, -.1), (.1, -.6), (-.6, -.55)], "mint", q, closed=True)] + ([nt([(-.62 + .1 * C(a), .12 + .1 * S(a)) for a in np.linspace(0, 2 * PI, 5, endpoint=False)], "tone", q, 0.05, True)] if q == 2 else [])
for n_, f in (("moon", s_moon), ("cup", s_cup), ("note", s_note), ("leaf", s_leaf), ("fish", s_fish)): add("light-" + n_, sign(f), True)
def lanterns(q):   # a string of lanterns across the canyon, 36 m from -x to +x (its ends vanish in the walls), hangs 3 m through
    P = [(x, -3.0 * (1 - (x / 18) ** 2), 0) for x in np.linspace(-18, 18, 13)]; g = [tube(P, 0.07, 3, "dark", ("dark", "dark"))]
    for i, (x, y, z) in enumerate(P[1:-1]): g.append(lathe([(0, -1.55), (0.60, -1.00), (0.50, -0.36), (0.12, -0.04)] if q == 2 else [(0, -1.55), (0.62, -0.85), (0, -0.04)], 6 if q == 2 else 4, ("rose", "tone", "mint", "lilac")[i % 4], 1, 80).tf(t=(x, y, z)))
    return g
add("lanterns", lanterns)
add("mesa-1", lambda q: [stack([(-30, 8, 40, 26), (8, 26, 34, 22), (26, 34, 36, 24)], 21, 0)])      # far away, behind everything
add("mesa-2", lambda q: [stack([(-30, 14, 22, 20), (14, 40, 17, 15), (40, 52, 19, 17), (52, 58, 12, 11)], 27, 0)])
