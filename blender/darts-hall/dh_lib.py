"""What every piece of the Darts show hall shares: my toy library (blender/crowd/toy_lib.py), the hall's colours, a few shapes.
Blender x = right, z = up, -y = toward the player (three.js +z). Sizes in the game's metres (Foxino is 1.2 m tall here)."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'crowd'))
sys.dont_write_bytecode = True
import toy_lib as T
from toy_lib import Geo, V3, extrude, lathe, mix, oklab, hexrgb, rbox, round_outline, s2l, tube

NEW = {
    'indigo': ('#6F60DC', '#40339C', '#2B2174', '#1B1450'),
    'night':  ('#4B40A8', '#2A2268', '#1D174F', '#110D36'),
    'violet': ('#B79BFF', '#8B5CF6', '#5C3CC6', '#392480'),
    'turq':   ('#86F2E2', '#19C9BE', '#128CAC', '#15497C'),
    'pink':   ('#FF9FD8', '#E84FB5', '#AC2F9C', '#5E2280'),
    'gold':   ('#FFF08A', '#FFC928', '#EE8F34', '#8C4A5E'),
    'royal':  ('#7FB2FF', '#2F6BFF', '#2C44CC', '#251F80'),
    'green':  ('#A6EF7A', '#4CC25C', '#1D8A70', '#145066'),
    'ice':    ('#E8FBFF', '#9FDDFB', '#5B93DC', '#374A96'),
    'steel':  ('#FFFFFF', '#D9DDF2', '#8E90C4', '#4A4788'),
    'red':    ('#FF9A7C', '#FF5648', '#C9304F', '#761F58'),
    'lampw':  ('#FFFFFF', '#FFFFFF', '#FFFFFF', '#FFFFFF'),
}
T.RAMPS.update(NEW)
T.LAB.update({k: [oklab(s2l(hexrgb(h))) for h in v] for k, v in NEW.items()})


def face(g):
    """a piece turned round z now looks at the player: its top (+z) becomes the front (-y)"""
    return g.move(rot=(90, 0, 0))


def ringrib(r, d, w, h, n, arc=None):
    """a raised line on the board, r = its radius, d = the face it lies on, w = half its width"""
    g = Geo()
    A = arc or (0, math.tau)
    m = n + (1 if arc else 0)
    R = [[], [], []]
    for i in range(m):
        t = A[0] + (A[1] - A[0]) * i / n
        c, s = math.cos(t), math.sin(t)
        R[0].append(g.v(((r - w) * c, -d + .001, (r - w) * s), (-c * .8, -.6, -s * .8)))
        R[1].append(g.v((r * c, -d - h, r * s), (0, -1, 0)))
        R[2].append(g.v(((r + w) * c, -d + .001, (r + w) * s), (c * .8, -.6, s * .8)))
    g.strip(R[0], R[1], not arc), g.strip(R[1], R[2], not arc)
    return g


def rayrib(t, r0, r1, d, w0, w1, h):
    g = Geo()
    c, s = math.cos(t), math.sin(t)
    q = []
    for r, w in ((r0, w0), (r1, w1)):
        q.append([g.v((r * c - s * k * w, -d + (.001 if k else -h), r * s + c * k * w), (-s * k * .8, -.6 if k else -1, c * k * .8)) for k in (-1, 0, 1)])
    g.strip(q[0], q[1], False)
    return g


def annulus(r0, r1, d, t0, t1, n, nor=(0, -1, 0)):
    g = Geo()
    A = [g.v((r1 * math.cos(t0 + (t1 - t0) * i / n), -d, r1 * math.sin(t0 + (t1 - t0) * i / n)), nor) for i in range(n + 1)]
    if r0 < 1e-6:
        g.fan(g.v((0, -d, 0), nor), A, False)
        return g
    B = [g.v((r0 * math.cos(t0 + (t1 - t0) * i / n), -d, r0 * math.sin(t0 + (t1 - t0) * i / n)), nor) for i in range(n + 1)]
    g.strip(A, B, False)
    return g


def shape(k, r):
    """the kit's answer shapes: 0 triangle, 1 circle, 2 square, 3 star; r = about the radius"""
    if k == 1:
        return [(r * math.cos(math.tau * i / 16), r * math.sin(math.tau * i / 16)) * 2 for i in range(16)]
    if k == 3:
        P = [((r * 1.15 if i % 2 == 0 else r * .58) * math.cos(math.pi / 2 + math.pi * i / 5), (r * 1.15 if i % 2 == 0 else r * .58) * math.sin(math.pi / 2 + math.pi * i / 5)) for i in range(10)]
        return round_outline(P, [r * .16 if i % 2 == 0 else r * .08 for i in range(10)], 2)
    n, a, q = (3, math.pi / 2, 1.28) if k == 0 else (4, math.pi / 4, 1.2)
    return round_outline([(r * q * math.cos(a + math.tau * i / n), r * q * math.sin(a + math.tau * i / n) - (r * .16 if k == 0 else 0)) for i in range(n)], r * .28, 3)


def ramp(name, up=0.0):
    """paint: this ramp, the height as it is, a little lighter or darker"""
    return lambda p, n, h, d: (name, h + up, d)
