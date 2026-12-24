"""idea B of the sheet, rough only: the flying squirrel who carries words in his cheeks. Not part of the kit"""
from neon_lib import *
def squirrel(q, nm):
    P = np.array([(0.9, 1.5), (2.9, 2.3), (3.2, 1.9), (2.7, 0.2), (3.0, -1.7), (2.7, -2.1), (0.9, -1.6), (-0.9, -1.6), (-2.7, -2.1), (-3.0, -1.7), (-2.7, 0.2), (-3.2, 1.9), (-2.9, 2.3), (-0.9, 1.5)]); sk = plate(P[::-1], 0.05, "tint", "belly", "belly", "mint", 0.03, inset=0.14)
    b = [sk.warp(lambda p: (p[0], p[1] + 0.05 * p[0] ** 2, p[2])), ball(1, 14, "tint", (0.92, 0.62, 1.75), 7), plate(rrect(1.5, 2.2, 0.5, 3), 0.05, "deep", "belly", "belly", None, 0.04, y=0.60)]
    b += [ball(0.26, 8, "belly", (1, .6, 1.2), 4).tf(t=(s * x, 0.42, z)) for s in (1, -1) for x, z in ((3.05, 2.15), (2.85, -1.95))]
    hd = [ball(0.86, 14, "tint", (1.05, 0.92, 0.95), 7), ball(0.42, 10, "belly", (1.1, .8, .9), 5).tf(t=(0, -0.22, 0.62)), ball(0.12, 7, "rose", (1.2, .8, .8), 4).tf(t=(0, 0.02, 1.00))]; ch = []
    for s, k in ((1, 1), (-1, 2)): hd += [tf(eye(0.34, 2), Y(s * 26) @ X(-10), (s * 0.44, 0.26, 0.58)), lathe([(0.10, 0), (0.34, 0.16), (0.30, 0.55), (0, 0.66)], 9, "tint", 1, 70).tf(Z(-s * 24), (s * 0.50, 0.58, -0.12)), ball(0.2, 7, "rose", (1, 1.2, .5), 4).tf(Z(-s * 24), (s * 0.62, 0.94, 0.10))]; ch.append(Node(nm("cheek-%d" % k), [ball(0.62, 12, "belly", (1, .92, 1), 6)], (s * 0.86, -0.18, 0.24)))
    T = [tuft((0, 0, 0), (0, .1, -1), .1, .1, "tint")]; tl = []
    for i in range(9): t = i / 8; w = 0.55 + 0.75 * S(PI * min(1, t * 1.05)); tl.append(front(rrect(2 * w * 0.80, 0.55 + 0.25 * S(PI * t), 0.26, 2) + np.array([0, 0.9 * t * t]), -4.0 * t))
    s_ = Part(70); s_.loft(tl, ["tint", "tint", "deep", "tint", "deep", "tint", "deep", "belly"], 1, ("tint", "belly")); s_.out()
    return Node(nm(), b, O, [Node(nm("head"), hd, (0, 0.24, 2.15), ch), Node(nm("tail"), [s_], (0, 0.16, -1.5))])
thing("squirrel", squirrel)
def nut(q, nm): return Node(nm(), [ball(0.72, 12, "tint", (1, 1, .55), 6), torus(0.74, 0.07, "tone", 16, 4)], O, [Node(nm("face"), [card(1.1, 0.5, -0.47)])])
thing("word-ball", nut)
