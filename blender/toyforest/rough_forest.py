"""Toy Trail in a normal green forest (Blender B): ROUGH shapes to choose from. Nothing here is a finished model.

  blender -b --factory-startup <foxino-ride-face.blend> --threads 4 -P rough_forest.py -- --lib <folder with toy_lib.py + toy_forest.py> --out <folder>
          [--only ramp1,gate2,...] [--views main,ride] [--dry]

Own scene, Blender axes: he rides along +Y, x = his right, z up. Sizes: COURSE.json version 1 (Coder 2). --dry = build and measure, no pictures.
Trees, bushes, rocks, flowers and the forester's hut in the pictures are Blender C's (toy/c), only as scenery. No animals (Michal, 2 Dec 2026).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

A = sys.argv[sys.argv.index('--') + 1:]
arg = lambda k, d=None: A[A.index('--' + k) + 1] if '--' + k in A else d
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, '..', 'toybeach'))
sys.path.insert(0, arg('lib'))
import toy_lib as T                                                                    # noqa: E402
import toy_forest as TM                                                                # noqa: E402
import far_worlds as FW                                                                # noqa: E402
from toy_lib import Geo, balls, extrude, geodesic, lathe, rbox, round_outline, tube    # noqa: E402

OUT, DRY = arg('out'), '--dry' in A
V3 = Vector

# Green forest: ground 8EDB4B / 7CCB4A, plants 3DB66B, wood A8623A, stone 6B7394, accents coral and cream (light / base / shade / deep)
T.RAMPS.update({
    "plank": ("#FFD9A0", "#EDB06E", "#C0735F", "#6F3E60"),
    "timber": ("#FFC98A", "#E39A5C", "#B0605F", "#6B3A60"),
    "acorn": ("#FFCB7E", "#E0964A", "#A85A50", "#64304C"),
    "cap": ("#A87350", "#7C4A34", "#573246", "#38203C"),
    "moss": ("#B4E565", "#62BE50", "#2F8E6E", "#1C5C68"),
    "gold": ("#FFE573", "#FFC928", "#E8933A", "#9A4A5A"),
    "ink": ("#4A4080", "#221C46", "#1B1638", "#120E28"),
    "glow": ("#FFFFF0", "#FFF6BE", "#FFE27A", "#F2B84A"),
    "hole": ("#6A4238", "#4A2C34", "#35203A", "#241632"),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}
rnd = random.Random(5)


# ------------------------------------------------------------------ helpers
def crom(P, n=6):
    """a soft curve through the points"""
    P = [V3(p) for p in P]
    Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


lerps = FW.lerps


def aim(g, p, d, roll=0.0):
    """turn the piece's z axis into the direction d and put its origin at p"""
    R = V3(d).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')
    g.V = [R @ v + V3(p) for v in g.V]
    g.N = [R @ n for n in g.N]
    return g


def place(g, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """move a painted group; its gradient heights go with it"""
    g.move(loc, rot, s)
    g.M = [m and (m[0], None if m[1] is None else m[1] * s + loc[2], None if m[2] is None else m[2] * s + loc[2], *m[3:]) for m in g.M]
    return g


def ell(x, y, z, r, ramp, s=(1, 1, 1), rot=(0, 0, 0), f=3, h=None, ao=0.5):
    """a soft ball or egg"""
    g = Geo()
    P, F = geodesic(f)
    for p in P:
        g.v(p * r * (1 + 0.13 / f / f), p)
    for t in F:
        g.tri(*t)
    q = r * s[2] * 1.1
    return g.move((x, y, z), rot, s).look(ramp, z - q, z + q, ao=ao, h=h)


def cone(p, d, r, L, ramp, sides=6, h=0.6, ao=0.3, scale=(1, 1, 1)):
    return aim(lathe([(r, 0), (r * 0.72, L * 0.4), (r * 0.3, L * 0.85), (0, L)], sides).move(scale=scale), p, d).look(ramp, h=h, ao=ao)


def leaf(p, d, L, w, ramp="leaf", roll=0.0, h=0.7):
    g = tube([(0, 0, 0), (0, 0, L * 0.18), (0, 0, L * 0.5), (0, 0, L * 0.82), (0, 0, L)], [0.03 * L, w * 0.36, w * 0.5, w * 0.3, 0.02 * L], 6, dome=False)
    return aim(g.move(scale=(1, 0.3, 1)), p, d, roll).look(ramp, h=h, ao=0.4)


def cut(p, d, r, sides=14, rings=(0.52, 0.2)):
    """the sawn face of a log: cream wood with year rings"""
    g = lathe([(r * 0.86, 0), (r * 0.80, r * 0.05), (0, r * 0.07)], sides).look("cream", h=0.62, ao=0.4)
    for q in rings:
        g.add(lathe([(r * (q + 0.055), r * 0.05), (r * q, r * 0.092), (r * (q - 0.055), r * 0.055)], sides).look("plank", h=0.42, ao=0.0))
    return aim(g, p, d)


def log(p0, p1, r, sides=14, ramp="bark", taper=1.0, ends=(1, 1), z=None, ao=0.7):
    """a fat round log with soft rims and cream sawn faces"""
    p0, p1 = V3(p0), V3(p1)
    d = p1 - p0
    L = d.length
    d.normalize()
    e = 0.2 * r
    q = r * taper
    g = aim(lathe([(r * 0.84, 0), (r * 0.965, e * 0.35), (r, e), (q, L - e), (q * 0.965, L - e * 0.35), (q * 0.84, L)], sides), p0, d)
    k = abs(d.z)
    z0, z1 = z or (min(p0.z, p1.z) - r * (1 - k) * 1.1, max(p0.z, p1.z) + r * (1 - k) * 1.1)
    g.look(ramp, z0, z1, ao=ao)
    if ends[0]:
        g.add(cut(p0, -d, r, sides))
    if ends[1]:
        g.add(cut(p1, d, q, sides))
    return g


def loop(fn, r, n, sides, ramp, **k):
    """a closed ring along fn(angle)"""
    P = [V3(fn(math.tau * i / n)) for i in range(n)]
    g = Geo()
    rows = []
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]).normalized()
        u = V3((p.x, 0, p.z)) - t * t.dot(V3((p.x, 0, p.z)))
        u.normalize()
        w = t.cross(u)
        rows.append([g.v(p + (u * math.cos(a) + w * math.sin(a)) * r, u * math.cos(a) + w * math.sin(a)) for a in (math.tau * j / sides for j in range(sides))])
    for i in range(n):
        g.strip(rows[i], rows[(i + 1) % n])
    return g.look(ramp, **k)


def acorn(s=1.0, nut="acorn", capr="cap"):
    """an acorn standing on its tip, 1.2 high"""
    g = lathe([(0, 0), (0.05, 0.03), (0.2, 0.13), (0.33, 0.32), (0.375, 0.54), (0.34, 0.74)], 14).look(nut, 0.0, 0.95, ao=0.5)
    g.add(lathe([(0.34, 0.66), (0.44, 0.69), (0.465, 0.78), (0.39, 0.92), (0.22, 1.02), (0, 1.05)], 14).look(capr, 0.55, 1.1, ao=0.4))
    g.add(tube([(0, 0, 1.02), (0.02, 0, 1.14), (0.07, 0, 1.24)], [0.06, 0.05, 0.045], 6).look(capr, h=0.6, ao=0.2))
    return place(g, s=s)


def eye(x, y, z, r, look=(0, -1, 0)):
    """a dark eye with a light spot"""
    d = V3(look).normalized()
    g = ell(x, y, z, r, "ink", f=3, h=0.4, ao=0)
    p = V3((x, y, z)) + d * r * 0.72 + V3((-0.34, 0, 0.42)) * r
    return g.add(ell(p.x, p.y, p.z, r * 0.3, "cream", f=2, h=1.0, ao=0))


def bunting(p0, p1, sag, n, size=0.62):
    """a rope with cloth triangles, no signs on them"""
    p0, p1 = V3(p0), V3(p1)
    at = lambda t: p0.lerp(p1, t) - V3((0, 0, sag * 4 * t * (1 - t)))
    g = tube([at(k / 12) for k in range(13)], 0.045, 6).look("cream", h=0.6, ao=0)
    yaw = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x))
    for k in range(n):
        t = (k + 0.5) / n
        o = round_outline([(-size * 0.46, 0.03), (0, -size), (size * 0.46, 0.03)], [0.03, size * 0.13, 0.03], 3)
        s = at(t + 0.01) - at(t - 0.01)
        g.add(extrude(o, 0.07, 0.025, back=True).move((0, -0.035, 0), rot=(0, -math.degrees(math.atan2(s.z, V3((s.x, s.y, 0)).length)), 0)).move(at(t), rot=(0, 0, yaw))
              .look(("coral", "cream", "sky")[k % 3], h=0.62, ao=0.2))
    return g


# ------------------------------------------------------------------ the two ramps: 16 m long, 5.2 m high, ride 6 m wide (|x| < 3)
RL, RH = 16.0, 5.2


def rh(y):
    return RH * (max(0.0, min(RL, y)) / RL) ** 1.8


def deck(rail="cream", n=16):
    """planks across, exactly on the course's profile, and a fat round log along each edge; the last plank and the lip carry the coral (here you take off),
    three painted arrows"""
    g = Geo()
    for k in range(n):
        y = RL * (k + 0.5) / n
        t = math.degrees(math.atan2(rh(y + 0.3) - rh(y - 0.3), 0.6))
        g.add(rbox(6.1, RL / n - 0.07, 0.3, 0.09, 1).move((0, 0, -0.3)).move((0, y, (rh(y - 0.5) + rh(y + 0.5)) / 2), rot=(t, 0, 0)).look("coral" if k == n - 1 else "wood", h=0.8 if k == n - 1 else 0.86 if k % 2 else 0.66, ao=0.0))
    for y0 in (4.6, 7.8, 11.0):
        for sx in (-1, 1):
            a = Geo()
            rows = [[a.v((sx * 1.75 * t, y, rh(y) + 0.05), (0, -0.25, 1)) for y in (y0 + 1.5 * (1 - t), y0 + 1.5 * (1 - t) + 0.72)] for t in (k / 6 for k in range(7))]
            for p, q in zip(rows, rows[1:]):
                a.quad(p[0], p[1], q[1], q[0])
            g.add(a.look("cream", h=0.95, ao=0.0))
    for sx in (-1, 1):
        c = [(sx * 3.34, y, rh(y) + 0.02) for y in (-0.25, 1.5, 3, 5, 7, 9, 11, 13, 14.6, 16.15)]
        g.add(tube(c, 0.36, 12).look(rail, -0.6, 5.9, ao=0.5))
        if rail == "white":                                                            # birch: short dark marks
            for k in range(15):
                y = 0.9 + 1.02 * k
                a = math.radians(90 + sx * (50 + 95 * ((k * 7) % 5) / 4 - 60))
                n_ = V3((math.cos(a), 0, math.sin(a)))
                g.add(aim(ell(0, 0, 0, 0.13, "slate", (1.0, 1.7, 0.16), f=2, h=0.3, ao=0), V3((sx * 3.34, y, rh(y) + 0.02)) + n_ * 0.355, n_))
        g.add(cut(V3(c[0]) - V3((0, 0.23, 0)), (0, -1, 0), 0.40, 12)).add(cut(V3(c[-1]) + V3((0, 0.2, 0.12)), (0, 0.85, 0.5), 0.40, 12))
    return g.add(tube([(-3.3, 16.1, 5.0), (3.3, 16.1, 5.0)], 0.27, 12).look("coral", 4.7, 5.4, ao=0.3))


def ramp1():
    """THE ACORN STORE: the whole ramp is a pile of fat logs, and somebody has stuffed a whole winter of acorns into every gap and hollow log"""
    g = deck()
    r = 0.52
    side = {}
    for j in range(5):
        z = 0.5 + 0.93 * j
        y = 15.35 - 0.52 * (j % 2)
        while y > 3 and z + r * 0.9 < rh(y - r * 0.8) - 0.28:
            hollow = (j, round(y)) in HOLLOW
            x = 3.62 + 0.3 * rnd.random()
            g.add(log((-x, y, z), (x, y, z), r, 14, ends=(not hollow, not hollow)))
            for sx in (-1, 1):
                side[j, round(y), sx] = (sx * x, y, z)
                if hollow:                                                             # an open log full of acorns
                    g.add(aim(lathe([(r * 0.86, 0), (r * 0.78, r * 0.05), (r * 0.70, 0.0), (r * 0.66, -0.12), (0, -0.14)], 14), (sx * x, y, z), (sx, 0, 0)).look("hole", h=0.45, ao=0.2))
                    g.add(aim(lathe([(r * 0.88, 0.0), (r * 0.82, 0.05), (r * 0.72, 0.03), (r * 0.68, -0.05)], 14), (sx * x, y, z), (sx, 0, 0)).look("cream", h=0.65, ao=0.2))
                    for dy, dz, t in ((-0.15, -0.14, 20), (0.16, -0.12, -25), (0.0, 0.12, 5)):
                        g.add(place(acorn(0.36), (sx * (x - 0.06), y + dy, z + dz - 0.2), (t, sx * 24, 0)))
            y -= 1.05
    for sx in (-1, 1):
        for y, z, s, t in ((14.85, 3.72, 0.4, 30), (12.2, 2.35, 0.4, -20), (9.6, 1.42, 0.36, 25), (13.6, 1.0, 0.38, -30), (10.6, 0.95, 0.36, 10)):   # acorns pushed into the gaps
            g.add(place(acorn(s), (sx * 3.72, y, z - 0.1), (t, sx * 70, 0)))
        g.add(log((sx * 5.7, 15.0, 0), (sx * 5.7, 15.0, 6.1), 0.56, 16, taper=0.9))   # a trunk on each side of the lip, a giant acorn on it
        g.add(lathe([(1.0, 0), (0.74, 0.2), (0.6, 0.7), (0.56, 1.1)], 14).move((sx * 5.7, 15.0, 0)).look("bark", 0, 5, ao=0.6))
        g.add(place(acorn(2.05), (sx * 5.7, 15.0, 6.0), (0, sx * 5, 0)))
        for k in range(3):
            g.add(leaf((sx * 5.7, 15.0, 8.35), (math.cos(2.1 * k + 0.6), math.sin(2.1 * k + 0.6), 0.45), 1.25, 0.7, "leaf", h=0.72))
        for x, y, z, s, t in ((4.95, 11.9, 0, 0.62, 78), (5.55, 12.4, 0, 0.66, 85), (5.0, 12.75, 0, 0.6, 95), (5.2, 12.35, 0.42, 0.62, 80), (6.3, 11.6, 0, 0.5, 60)):   # a heap on the ground
            g.add(place(acorn(s), (sx * x, y, z + 0.22 * s / 0.6), (t, 0, 30 * x)))
    return g


HOLLOW = {(0, 15), (0, 12), (1, 13), (2, 14), (1, 10), (3, 15)}


def birdhouse(ramp, roof):
    """1.5 wide, 2.2 high, a round hole, nobody at home"""
    g = rbox(1.35, 1.2, 1.35, 0.2, 2, taper=1.06, swell=0.03).look(ramp, 0, 1.5, ao=0.5)
    o = round_outline([(-0.72, 0), (0.72, 0), (0, 0.72)], [0.05, 0.05, 0.12], 3)
    g.add(extrude(o, 1.16, 0.05, back=True).move((0, -0.58, 1.27)).look(ramp, 0, 2.0, ao=0.5))
    for sx in (-1, 1):
        g.add(rbox(1.42, 1.75, 0.2, 0.085, 2).move((sx * 0.5, 0, 1.55), rot=(0, sx * 43, 0)).look(roof, 1.1, 2.3, ao=0.4))
    g.add(tube([(0, -0.92, 2.06), (0, 0.92, 2.06)], 0.13, 8).look(roof, h=0.75, ao=0.2))
    ring = lathe([(0.46, 0), (0.47, 0.06), (0.41, 0.1), (0.36, 0.05), (0.35, 0)], 18)
    g.add(aim(ring, (0, -0.66, 0.86), (0, -1, 0)).look("cream", h=0.8, ao=0.2))
    g.add(aim(lathe([(0.37, 0.0), (0, 0.012)], 18), (0, -0.675, 0.86), (0, -1, 0)).look("hole", h=0.4, ao=0))
    g.add(tube([(0, -0.6, 0.33), (0, -1.0, 0.33)], 0.06, 8).look("bark", h=0.6))
    return g


def ramp2():
    """BIRD HOUSE STREET: a plank ramp on fat round posts with birch rails; a street of bright bird houses climbs up with him on both sides"""
    g = deck("white")
    for sx in (-1, 1):
        for y in (4.6, 8.6, 12.2, 15.3):
            g.add(log((sx * 3.34, y, 0), (sx * 3.34, y, rh(y) - 0.25), 0.44, 14, ends=(0, 0)))
            g.add(lathe([(0.72, 0), (0.55, 0.16), (0.45, 0.5)], 14).move((sx * 3.34, y, 0)).look("bark", 0, 4, ao=0.6))
        for y0, y1 in ((8.6, 12.2), (12.2, 15.3)):
            g.add(log((sx * 3.34, y0, 0.5), (sx * 3.34, y1, rh(y1) - 0.8), 0.2, 10, "timber", ends=(0, 0)))
    for y in (8.6, 12.2, 15.3):
        g.add(log((-6.35, y, rh(y) - 0.72), (6.35, y, rh(y) - 0.72), 0.27, 12, "timber"))
        if y > 12:
            g.add(log((-3.9, y, rh(y) * 0.42), (3.9, y, rh(y) * 0.42), 0.24, 12, "timber"))
    H = ((8.6, 3.0, "sky", "bark"), (12.2, 4.75, "coral", "moss"), (15.3, 6.45, "cream", "coral"))
    for sx in (-1, 1):
        for i, (y, z, ramp, roof) in enumerate(H if sx < 0 else (H[0][:2] + H[1][2:], H[1][:2] + H[2][2:], H[2][:2] + H[0][2:])):
            g.add(log((sx * 5.92, y, 0), (sx * 5.92, y, z), 0.32, 12, ends=(0, 0)))
            g.add(place(birdhouse(ramp, roof), (sx * 5.92, y, z), (0, 0, -sx * 14), 1.12))
    return g


def ring():
    """a hoop of three bent branches wound round each other, leaves and acorns; the light stripe runs along the inside. Hole 4.2, outside 5.2"""
    g = Geo()
    for k in range(3):
        g.add(loop(lambda a: ((4.74 + 0.19 * math.cos(6 * a + math.tau * k / 3)) * math.cos(a), 0.2 * math.sin(6 * a + math.tau * k / 3),
                              (4.74 + 0.19 * math.cos(6 * a + math.tau * k / 3)) * math.sin(a)), 0.2, 72, 8, ("bark", "timber", "bark")[k], z0=-5, z1=5, ao=0.6))
    for k in range(11):
        a = math.tau * k / 11 + 0.2
        p = V3((5.0 * math.cos(a), -0.12, 5.0 * math.sin(a)))
        for j, (t, L) in enumerate(((-0.75, 0.95), (0.05, 1.1), (0.8, 0.9))):
            g.add(leaf(p, (math.cos(a + t), -0.35 + 0.3 * j, math.sin(a + t)), L, 0.55, ("leaf", "moss", "leaf2")[(k + j) % 3], roll=20 * j, h=0.66))
        if k % 3 == 0:
            g.add(place(acorn(0.5), (p.x * 0.99, -0.42, p.z * 0.99 - 0.3), (12, 10, 0)))
    s = loop(lambda a: (4.33 * math.cos(a), -0.12, 4.33 * math.sin(a)), 0.105, 72, 8, "glow", h=0.8, ao=0)
    s.mat = ["M_ToyGlow"] * len(s.mat)
    return g.add(s)


# ------------------------------------------------------------------ the two finish gates: free inside |x| < 4.4 up to 5.6 m, at most 8 m high
def blank(w, h, z, y):
    """FinishPlate: a flat cream board in a wooden frame, for the word"""
    g = rbox(w + 0.36, 0.3, h + 0.3, 0.13, 2).move((0, y + 0.1, z - 0.15)).look("bark", z - 0.5, z + h + 0.5, ao=0.4)
    return g.add(rbox(w, 0.3, h, 0.1, 2, tilt=0.02).move((0, y - 0.03, z)).look("cream", h=0.75, ao=0.2))


def post(x, h, r=0.7, sides=16):
    """a thick trunk with roots, a sawn branch and a moss foot"""
    sx = 1 if x > 0 else -1
    g = log((x, 0, 0), (x, 0, h), r, sides, taper=0.9, ends=(0, 1))
    for k in range(5):
        a = math.tau * k / 5 + 0.4
        d = V3((math.cos(a), math.sin(a), 0))
        g.add(tube([V3((x, 0, 1.0)) + d * r * 0.55, V3((x, 0, 0.35)) + d * r * 1.0, V3((x, 0, 0.02)) + d * r * 1.75], [r * 0.32, r * 0.34, r * 0.16], 8).look("bark", 0, h * 0.8, ao=0.6))
    g.add(log((x + sx * r * 0.5, 0, h * 0.52), (x + sx * (r + 0.6), -0.1, h * 0.52 + 0.45), r * 0.3, 10, ends=(0, 1)))
    for k, t in enumerate((-0.5, 0.35, 1.1)):
        g.add(leaf((x + sx * (r + 0.42), -0.1, h * 0.52 + 0.4), (sx * math.cos(t), -0.35, math.sin(t) + 0.25), 0.85, 0.5, ("leaf", "moss", "leaf")[k], h=0.7))
    return g


def gate1():
    """HIGH FIVE: two old trees lean toward each other, hold the plate with their lower branches and clap their upper ones above it"""
    g = Geo()
    for sx in (-1, 1):
        P = lambda *p: [(sx * x, y, z) for x, y, z in p]
        c = crom(P((6.55, 0, -0.2), (6.2, 0, 1.6), (5.8, 0.05, 3.4), (5.75, 0.15, 4.9), (6.4, 0.35, 6.2)), 4)
        g.add(tube(c, lerps([0.86, 0.68, 0.62, 0.56, 0.36], len(c)), 14).look("bark", 0, 8.5, ao=0.6))
        for k in range(5):                                                             # roots
            a = math.tau * k / 5 + 0.4
            d = V3((math.cos(a), math.sin(a), 0))
            g.add(tube([V3((sx * 6.45, 0, 1.0)) + d * 0.45, V3((sx * 6.5, 0, 0.35)) + d * 0.8, V3((sx * 6.5, 0, 0.02)) + d * 1.4], [0.25, 0.27, 0.12], 8).look("bark", 0, 8.5, ao=0.6))
        c = crom(P((5.8, 0.1, 4.5), (5.15, 0.0, 5.95), (3.7, -0.1, 6.95), (2.0, -0.15, 7.2), (0.62, -0.2, 6.98)), 4)   # the arm that claps
        g.add(tube(c, lerps([0.42, 0.36, 0.29, 0.25, 0.22], len(c)), 12).look("bark", 1.5, 7.6, ao=0.5))
        g.add(ell(sx * 0.33, -0.22, 7.08, 0.40, "timber", (0.92, 0.72, 1.0), f=4, h=0.62))
        for t, L in ((-3, 0.50), (22, 0.56), (48, 0.54), (78, 0.46)):                  # its twig fingers
            d = V3((sx * math.sin(math.radians(t)), -0.05, math.cos(math.radians(t))))
            q = V3((sx * 0.33, -0.24, 7.10)) + d * 0.26
            g.add(tube([q, q + d * L * 0.6, q + d * L], [0.125, 0.115, 0.095], 8).look("timber", h=0.7, ao=0.3))
        c = crom(P((5.8, -0.2, 4.1), (5.2, -0.5, 5.3), (4.0, -0.75, 6.0), (2.62, -0.95, 6.2)), 4)                    # the arm that holds the plate
        g.add(tube(c, lerps([0.36, 0.3, 0.25, 0.22], len(c)), 11).look("bark", 1.5, 7.6, ao=0.5))
        for z in (5.98, 6.22, 6.46):
            g.add(tube(P((2.62, -1.0, 6.2), (2.36, -1.16, z), (2.0, -1.15, z)), [0.12, 0.11, 0.09], 8).look("timber", h=0.68, ao=0.3))
        S = [(sx * 6.9, 0.75, 5.95, 1.2), (sx * 8.05, 0.4, 5.55, 1.05), (sx * 5.75, 0.85, 6.85, 0.9), (sx * 7.55, 0.5, 6.75, 0.95)]
        g.add(balls(S, 6, k=0.2, one=0.42).look("leaf", 4.2, 8.0, ao=0.95, fn=TM.puffs("leaf", S)))
        for x, z, t in ((4.35, 6.72, 0.9), (2.9, 7.3, 1.7), (3.3, 6.1, -1.2)):         # single leaves on the arms
            g.add(leaf((sx * x, -0.3, z), (sx * math.cos(t), -0.4, math.sin(t)), 0.62, 0.36, "leaf", h=0.75))
    return g.add(blank(4.4, 1.0, 5.72, -0.85))


def gate2():
    """THE GIANT BIKE: the whole gate is a huge wooden bike seen from the side; two slices of a giant tree are the wheels, he rides through under the
    frame, where the pedals would be"""
    g = Geo()
    R, X = 2.18, 6.9
    for sx in (-1, 1):
        g.add(aim(lathe([(R * 0.9, 0), (R * 0.975, 0.05), (R, 0.16), (R, 0.74), (R * 0.975, 0.85), (R * 0.9, 0.9)], 40), (sx * X, 0.45, R + 0.1), (0, -1, 0)).look("bark", 0, 6, ao=0.4))
        for d in (-1, 1):                                                              # the sawn faces: wide year rings, colour only
            for a, b, ramp in ((0, 0.10, "plank"), (0.10, 0.25, "cream"), (0.25, 0.33, "plank"), (0.33, 0.52, "cream"), (0.52, 0.60, "plank"), (0.60, 0.80, "cream"), (0.80, 0.91, "plank")):
                k_ = Geo()
                at = lambda q, n: (R * q * math.cos(math.tau * n / 40), 0, R * q * math.sin(math.tau * n / 40))
                rows = [[k_.v(at(q, n), (0, d, 0)) for n in range(40)] for q in (a, b) if q]
                if a:
                    k_.strip(rows[0], rows[1])
                else:
                    k_.fan(k_.v((0, 0, 0), (0, d, 0)), rows[0])
                g.add(k_.move((sx * X, d * 0.452, R + 0.1)).look(ramp, h=0.62, ao=0.0))
        for k in range(22):                                                            # knobs on the tyre, like on a mountain bike
            a = math.tau * (k + 0.5) / 22
            if abs(math.degrees(a) - 270) < 14:
                continue
            g.add(aim(rbox(0.36, 0.95, 0.26, 0.09, 1), (sx * X + (R - 0.05) * math.cos(a), 0, R + 0.1 + (R - 0.05) * math.sin(a)), (math.cos(a), 0, math.sin(a))).look("bark", 0, 6, ao=0.3))
        g.add(log((sx * X, -0.92, R + 0.1), (sx * X, 0.92, R + 0.1), 0.34, 14, "bark"))
        for q in (-1, 1):                                                              # wedges, so that it does not roll away
            g.add(log((sx * X + q * 1.28, -0.75, 0.24), (sx * X + q * 1.28, 0.75, 0.24), 0.25, 10))
    for y in (-0.68, 0.68):                                                            # the stays at the back wheel, the fork at the front wheel
        g.add(tube(crom([(-X, y, R + 0.1), (-6.0, y, 4.3), (-5.2, y * 0.5, 6.1)], 4), 0.24, 11).look("timber", 1.2, 7.4, ao=0.5))
        g.add(tube(crom([(X, y, R + 0.1), (6.35, y, 4.2), (5.45, y * 0.5, 6.1)], 4), 0.24, 11).look("timber", 1.2, 7.4, ao=0.5))
    g.add(log((-5.6, 0, 6.18), (5.75, 0, 6.18), 0.42, 16, "timber"))                   # the frame
    g.add(log((-5.25, 0, 5.75), (-4.75, 0, 7.3), 0.3, 12, "timber", ends=(0, 0))).add(log((5.55, 0, 5.75), (4.95, 0, 7.3), 0.32, 12, "timber", ends=(0, 0)))
    g.add(balls([(-5.35, 0, 7.42, 0.40), (-4.7, 0, 7.42, 0.36), (-4.05, 0, 7.46, 0.24)], 5, k=0.35, one=0.4).look("coral", 6.9, 7.9, ao=0.4))   # the saddle
    for sy in (-1, 1):                                                                 # the handlebar, a forked branch with cream grips
        c = crom([(4.95, 0, 7.2), (4.75, sy * 0.35, 7.62), (4.25, sy * 0.72, 7.72), (3.6, sy * 0.85, 7.58)], 4)
        g.add(tube(c, 0.17, 10).look("bark", 6, 8, ao=0.3)).add(tube([(4.05, sy * 0.77, 7.70), (3.3, sy * 0.88, 7.48)], 0.24, 11).look("coral", h=0.7, ao=0.2))
    return g.add(blank(4.4, 1.0, 5.72, -0.72))


# ------------------------------------------------------------------ start gate, hut, stand, podium
def start():
    """START: two trunks, a small moss roof on the beam, two lanterns"""
    g = post(-5.45, 5.0, 0.55, 14).add(post(5.45, 5.0, 0.55, 14))
    g.add(log((-6.4, 0, 5.25), (6.4, 0, 5.25), 0.42, 14)).add(log((-5.7, 0, 6.05), (5.7, 0, 6.05), 0.3, 12, "timber"))
    for sx in (-1, 1):
        g.add(log((sx * 3.2, 0, 5.3), (sx * 4.0, 0, 6.0), 0.17, 8, "timber", ends=(0, 0)))
        g.add(rbox(12.4, 1.35, 0.26, 0.11, 2).move((0, sx * 0.5, 6.42), rot=(-sx * 34, 0, 0)).look("moss", 5.9, 7.2, ao=0.5))
        g.add(tube([(sx * 4.82, -0.1, 4.9), (sx * 4.82, -0.1, 4.62)], 0.04, 6).look("cap", h=0.5))
        g.add(lathe([(0.3, 0), (0.32, 0.06), (0.26, 0.1)], 10).move((sx * 4.82, -0.1, 3.95)).look("cap", h=0.5))
        q = lathe([(0.19, 0), (0.24, 0.2), (0.2, 0.44)], 10).move((sx * 4.82, -0.1, 4.03)).look("glow", h=0.7, ao=0)
        q.mat = ["M_ToyGlow"] * len(q.mat)
        g.add(q).add(lathe([(0.34, 0), (0.26, 0.12), (0.08, 0.24), (0, 0.25)], 10).move((sx * 4.82, -0.1, 4.45)).look("cap", h=0.6))
    g.add(tube([(-6.25, 0, 6.72), (6.25, 0, 6.72)], 0.17, 8).look("moss", h=0.8, ao=0.2))
    return g


SH, SL = 6.0, 15.0                                                                    # the start rock: height, length of the slide (my guess until COURSE.json version 2)


def sz(y):
    return SH * (1 - T.sstep(0.5, 0.5 + SL, y))


def surf(fn, us, vs, up):
    """a smooth sheet fn(u, v) with exact-looking normals on the side of `up`"""
    g, e = Geo(), 1e-3
    rows = []
    for u in us:
        row = []
        for v in vs:
            p = V3(fn(u, v))
            n = (V3(fn(u + e, v)) - p).cross(V3(fn(u, v + e)) - p)
            row.append(g.v(p, n if n.dot(V3(up)) > 0 else -n))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        g.strip(a, b, closed=False)
    return g


def rock():
    """THE START ROCK: three round steps of stone with grass on them; a smooth light slab runs down over their front, he picks up speed on it"""
    g = Geo()
    stone_ = lambda p, n, h, d: ("stone", h + 0.10 * T.sstep(0.55, 0.95, n.z), d)
    for z, low, pts in ((1.95, -0.4, [(-16.5, -21), (16.5, -21), (17, 3), (10, 9.3), (-9.5, 9.3), (-17, 4)]), (4.0, 1.0, [(-15, -20), (15, -20), (14.6, 0), (8.6, 5.6), (-9.4, 5.6), (-15, 1.5)]),
                        (SH, 3.0, [(-13.5, -19), (13.5, -19), (12.4, -3), (7.4, 1.0), (-10.4, 1.0), (-13.5, -3)])):
        o = round_outline(pts, 3.2, 5)
        g.add(extrude(o, z - low, 0.5).move((0, 0, 0), rot=(-90, 0, 0)).move((0, 0, z - 0.02)).look("stone", 0, 7.5, ao=0.6))
        lid = round_outline([(x * 1.012, y + 0.16 * (1 if y > -5 else -1)) for x, y in pts], 3.2, 5)
        g.add(extrude(lid, 0.42, 0.22).move((0, 0, 0), rot=(-90, 0, 0)).move((0, 0, z + 0.03)).look("lime", h=0.55, ao=0.35))
    r = random.Random(4)
    for x, y, z, s, t in ((5.9, 1.6, 3.9, 1.9, 20), (8.4, -0.2, 3.9, 2.3, 70), (-6.2, 1.8, 3.9, 2.0, 150), (-9.4, 1.9, 3.9, 2.4, 10), (-13.2, -0.6, 3.9, 2.0, 60), (5.6, 6.4, 1.9, 1.7, 40), (8.8, 5.2, 1.9, 2.4, 100),
                          (12.6, 2.6, 1.9, 2.1, 10), (-5.7, 6.5, 1.9, 1.6, 80), (-9.0, 6.5, 1.9, 2.5, 30), (-13.6, 3.6, 1.9, 2.2, 120), (5.3, 10.4, -0.1, 1.5, 0), (9.0, 10.0, -0.1, 2.3, 60), (14.5, 6.8, -0.1, 2.4, 20),
                          (-5.4, 10.6, -0.1, 1.6, 200), (-9.2, 10.4, -0.1, 2.6, 80), (-14.6, 7.4, -0.1, 2.5, 140)):      # round boulders at the feet of the steps
        b = TM.stone(1.35, 1.15, 0.92, [((0.75, -0.75, 0.80), 0.72), ((-0.85, -0.45, 0.75), 0.76), ((-0.3, 0.9, 0.7), 0.78)], 0.2, 2).look("stone", 0.0, 1.0, ao=0.7, fn=stone_)
        g.add(place(b, (x, y, z), (0, 0, t), s))
    prof = [(-3.75, -3.0), (-3.72, -1.6), (-3.6, -0.7), (-3.3, -0.2), (-2.85, 0.0), (-1.5, 0.04), (0, 0.05)]
    prof += [(-x, z) for x, z in reversed(prof[:-1])]
    X_ = lambda v: tuple(a + (b - a) * (v - int(v)) for a, b in zip(prof[min(int(v), 12)], prof[min(int(v) + 1, 12)]))
    ys = [-17, -13, -9, -5, -2] + [-0.5 + 18 * k / 26 for k in range(27)]
    g.add(surf(lambda y, v: (X_(v)[0], y, sz(y) + X_(v)[1] + 0.07), ys, range(13), (0, 0.2, 1)).look("cream", ao=0.3, fn=lambda p, n, h, d: ("stone", 1.05 if n.z > 0.55 and abs(p.x) < 3.1 else 0.62, d)))
    for y0 in (2.2, 5.6, 9.0):                                                         # painted arrows, down
        for sx in (-1, 1):
            rows = []
            a = Geo()
            for t in (k / 6 for k in range(7)):
                rows.append([a.v((sx * 1.35 * t, y, sz(y) + 0.15), (0, 0.4, 1)) for y in (y0 + 1.1 * (1 - t), y0 + 1.1 * (1 - t) + 0.6)])
            for p, q in zip(rows, rows[1:]):
                a.quad(p[0], p[1], q[1], q[0])
            g.add(a.look("coral", h=0.8, ao=0.0))
    return g.add(place(start(), (0, -0.4, SH)))


def bell(s):
    """a cowbell on a coral strap, for the fans"""
    g = lathe([(0.35, 0), (0.37, 0.05), (0.30, 0.36), (0.22, 0.58), (0.12, 0.66), (0, 0.67)], 12, squash=(1, 0.66)).look("stone", -0.1, 0.8, ao=0.3)
    g.add(lathe([(0, 0.02), (0.33, 0.02)], 12, squash=(1, 0.66)).look("ink", h=0.5, ao=0)).add(ell(0, 0, -0.03, 0.085, "slate", f=2, h=0.6))
    g.add(tube([(-0.1, 0, 0.6), (-0.09, 0, 0.86), (0, 0, 0.95), (0.09, 0, 0.86), (0.1, 0, 0.6)], 0.045, 7).look("coral", h=0.65, ao=0))
    return place(g, s=s)


def stand():
    """LOG STAND: three rows of split logs with coral and cream cushions, bunting, big cowbells to ring; empty: the game can put the other riders on it"""
    g = Geo()
    W = 5.4
    for r in range(3):
        y, z = 1.35 * r, 0.62 + 0.62 * r
        for x in (-4.3, 0, 4.3):
            for q in range(r + 1):
                g.add(log((x, y - 0.62, 0.24 + 0.62 * q), (x, y + 0.62, 0.24 + 0.62 * q), 0.31, 10))
        s = lathe([(0.47, 0), (0.54, 0.05), (0.56, 0.12), (0.56, 2 * W - 0.12), (0.54, 2 * W - 0.05), (0.47, 2 * W)], 14)
        s.V = [V3((v.x, min(v.y, 0.12), v.z)) for v in s.V]
        s.N = [V3((0, 1, 0)) if v.y > 0.115 else n for v, n in zip(s.V, s.N)]
        s = s.move((0, 0, 0), rot=(90, 0, 0)).move((0, 0, 0), rot=(0, 0, 90)).move((-W, y, z))
        g.add(s.look("bark", z - 0.6, z + 0.3))
        g.add(rbox(2 * W - 0.1, 0.92, 0.12, 0.05, 1).move((0, y, z + 0.08)).look("plank", h=0.6))
        for i in range(6):
            g.add(rbox(1.35, 0.72, 0.16, 0.075, 2).move((-4.4 + 1.76 * i, y, z + 0.17)).look("coral" if (i + r) % 2 else "cream", h=0.65))
    for sx in (-1, 1):
        g.add(log((sx * 6.1, -0.4, 0), (sx * 6.1, -0.4, 4.0), 0.26, 12)).add(log((sx * 6.1, 3.5, 0), (sx * 6.1, 3.5, 4.8), 0.28, 12))
        g.add(bunting((sx * 6.1, -0.4, 3.75), (sx * 6.1, 3.5, 4.55), 0.35, 6))
    g.add(bunting((-6.1, 3.5, 4.6), (0, 3.6, 4.6), 0.5, 9)).add(bunting((0, 3.6, 4.6), (6.1, 3.5, 4.6), 0.5, 9)).add(log((0, 3.6, 0), (0, 3.6, 4.8), 0.26, 12))
    for sx in (-1, 1):                                                                 # a frame with cowbells at each side
        for x in (7.0, 9.4):
            g.add(log((sx * x, 0.2, 0), (sx * x, 0.2, 2.9), 0.2, 11))
        g.add(log((sx * 6.7, 0.2, 2.75), (sx * 9.7, 0.2, 2.75), 0.2, 11, "timber"))
        for k, (x, s, t) in enumerate(((7.55, 0.95, 5), (8.2, 1.2, -6), (8.9, 1.0, 9))):
            g.add(place(bell(s), (sx * x, 0.2, 2.62 - 0.93 * s), (0, t, 0)))
    return g


STUMPS = ((0, 1.30, 0.98), (-1.95, 0.92, 0.88), (1.95, 0.62, 0.88))                 # x, top, radius (Coder 3's podium scene, 22 Dec); 4th: on the grass at x 3.35, y -0.75


def podium():
    """THREE STUMPS with level tops; the front of each stays free for the game's name plate (1.7 x 0.7 m), so roots only at the back and in the
    gaps; a gold acorn on the grass at the left, the spot of the 4th rider at the right stays free"""
    g = Geo()
    for x, h, r in STUMPS:
        g.add(lathe([(r * 1.03, 0), (r * 1.01, 0.12), (r, 0.3), (r, h - 0.09), (r * 0.985, h - 0.03), (r * 0.94, h)], 26).move((x, 0, 0)).look("bark", -0.1, h + 0.3, ao=0.6))
        for a, b, ramp in ((0, 0.12, "plank"), (0.12, 0.3, "cream"), (0.3, 0.4, "plank"), (0.4, 0.6, "cream"), (0.6, 0.7, "plank"), (0.7, 0.94, "cream")):    # year rings: colour only, all at one height
            k = [[g.v((x + r * q * math.cos(math.tau * n / 26), r * q * math.sin(math.tau * n / 26), h), (0, 0, 1)) for n in range(26)] for q in (a, b) if q]
            if a:
                g.strip(k[0], k[1])
            else:
                g.fan(g.v((x, 0, h), (0, 0, 1)), k[0])
            for q in range(len(g.V)):
                if g.M[q] is None:
                    g.M[q] = (ramp, 0, 1, 0.0, 1.0, 0.68, None)
        for a in (35, 90, 145):                                                        # roots, behind
            d = V3((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
            g.add(tube([V3((x, 0, 0.42)) + d * r * 0.84, V3((x, 0, 0.18)) + d * r * 1.08, V3((x, 0, 0.0)) + d * r * 1.38], [0.15, 0.18, 0.08], 8).look("bark", 0, h, ao=0.6))
    g.add(place(acorn(0.95, "gold", "bark"), (-3.35, 0.0, 0.02), (4, -7, 0)))
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        g.add(leaf((-3.35, 0.0, 0.05), (math.cos(a), math.sin(a), 0.28), 0.72, 0.4, ("leaf", "moss")[k % 2], h=0.7))
    for x, y, s, t in ((-1.02, 0.95, 1.3, 20), (3.05, 0.85, 1.2, 100)):
        g.add(TM.mushroom(0, s, t, 5).move((x, y, 0)))
        g.add(TM.mushroom(0, s * 0.62, t + 90, -8).move((x + 0.36, y - 0.1, 0)))
    return g


def cutout(az, el, R, foot=-6.0):
    """a flat far layer: the outline el over the angles az, its normals all toward him"""
    g = Geo()
    rows = []
    for low in (True, False):
        rows.append([g.v(FW.at(a, R, FW.up(R, foot if low else e)), -FW.at(a, 1)) for a, e in zip(az, el)])
    g.strip(rows[0], rows[1], closed=False)
    return g


def hills():
    """far forest hills, 3 layers in 3 greens that fade into the haze; all round him; drawn like the sky (origin = his eyes)"""
    w = FW.World('forest', '#CFEFE6')
    span, bumps, sheet = FW.span, FW.bumps, FW.sheet_of
    L = [(-150, 8.2, 34), (-104, 10.4, 30), (-62, 9.0, 26), (-28, 10.8, 24), (4, 8.8, 20), (30, 10.6, 22), (66, 9.2, 26), (106, 10.6, 30), (150, 9.0, 34)]
    w.add(sheet(span(-180, 180, 72), 330, bumps(-6, *L), -6, rows=2), '#8CCDBD', '#79BDB8', top=0.50, foot=1.0, el0=-4, el1=5, light='#B9E3B4')
    r = random.Random(3)

    def crowns(w0, w1, us, base, amp, shape):
        E = [-180.0]
        while E[-1] < 180:
            E.append(E[-1] + r.uniform(w0, w1))
        E[-1] = 180.0
        az, el = [], []
        for a, b in zip(E, E[1:]):
            h = amp * r.uniform(0.8, 1.2) * (b - a)
            for u in us:
                az.append(a + (b - a) * u)
                el.append(base((a + b) / 2) + h * shape(u))
        az.append(180.0)
        el.append(base(180))
        return az, el
    B = bumps(-6, (-160, 6.6, 40), (-96, 7.6, 34), (-44, 6.8, 26), (-8, 7.6, 22), (40, 6.6, 28), (92, 7.4, 34), (155, 6.8, 40))
    az, el = crowns(2.4, 3.9, (0, 0.47, 0.53), B, 0.95, lambda u: 1.0 if u else 0.0)                                                    # pines: slim, blunt points
    w.add(cutout(az, el, 250), '#5DBB92', '#5DBB92', top=0.34, foot=1.0, el0=-4.2, el1=3.6, light='#8FDB86', sun=0)
    B2 = bumps(-6, (-150, 5.4, 40), (-84, 4.9, 34), (-30, 5.5, 26), (14, 4.8, 24), (58, 5.6, 30), (120, 5.2, 40))
    az, el = crowns(7.5, 11, (0, 0.08, 0.26, 0.5, 0.74, 0.92), B2, 0.24, lambda u: max(0.0, 1 - (2 * u - 1) ** 2) ** 0.5)               # round tree tops
    w.add(cutout(az, el, 190), '#4FBE6E', '#4FBE6E', top=0.16, foot=1.0, el0=-4.6, el1=1.6, light='#A6E46C', sun=0)
    ob = w.mesh()
    nt = ob.data.materials[0].node_tree
    em = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(nt.nodes[-2].outputs['Color'] if 'Color' in nt.nodes[-2].outputs else [n for n in nt.nodes if n.type == 'VERTEX_COLOR'][0].outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
    ob.rotation_euler = (0, 0, math.pi)
    return ob


# ------------------------------------------------------------------ scene
sc = bpy.context.scene
root = bpy.data.objects['ride_root']
sys.path.insert(0, os.path.dirname(bpy.data.filepath))
from cliputil import setclip                                                           # noqa: E402

FOX = bpy.data.objects.new('FOX', None)
sc.collection.objects.link(FOX)
root.parent = FOX
FOX.rotation_mode = 'XYZ'
FOX.scale = (1.3, 1.3, 1.3)                                                            # RIDER_K of the game


def fox(x, y, z, pitch=0, turn=0, clip='pedal', fr=6):
    setclip(clip, fr)
    FOX.location = (x, y, z)
    FOX.rotation_euler = (math.radians(-pitch), 0, math.radians(180 + turn))
    bpy.context.view_layer.update()


def flat(name, hexc, pts, z):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z) for x, y in pts], [], [tuple(range(len(pts)))])
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*T.s2l(T.hexrgb(hexc)), 1)
    b.inputs['Roughness'].default_value = 0.8
    b.inputs['Specular IOR Level'].default_value = 0.1
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def wob(cx, cy, rx, ry, n=48, k=0.04):
    return [(cx + rx * math.cos(a) * (1 + k * math.sin(3 * a + cx)), cy + ry * math.sin(a) * (1 + k * math.cos(2 * a))) for a in (math.tau * i / n for i in range(n))]


def shoot(path, eye, at, fov, w_, h_):
    co.location = eye
    co.rotation_euler = (V3(at) - V3(eye)).to_track_quat('-Z', 'Y').to_euler()
    cam.angle_y = math.radians(fov)
    sc.render.resolution_x, sc.render.resolution_y = w_, h_
    sc.render.filepath = path
    FAR.location = eye                                                                 # (like the sky: it goes with the camera)
    bpy.ops.render.render(write_still=True)


KIT = {}


def scenery(name, x, y, s, turn=0, z=0.0):
    if name not in KIT:
        KIT[name] = T.to_object({'tree': TM.tree, 'bush': TM.bush, 'rock': TM.rock, 'flowers': TM.flowers, 'pine': TM.pine, 'birch': TM.birch, 'fern': TM.fern, 'hut': TM.hut, 'shrooms': TM.mushrooms}[name](0), 'kit_' + name, sc.collection)
        KIT[name].hide_render = True
    o = bpy.data.objects.new(name, KIT[name].data)
    sc.collection.objects.link(o)
    o.location, o.scale, o.rotation_euler = (x, y, z), (s, s, s), (0, 0, math.radians(turn))
    return o


TRAIL = 1.9                                                                            # half of the trail (version 2 gets narrower; my guess)


def ground(kind):
    """grass with soft stripes, the light trail with its round border, trees around; 'ramp': the pond behind the lip"""
    G = [flat('grass', '#8EDB4B', wob(0, 0, 160, 160, 64, 0), 0)]                      # ends in front of the far hills (190 m and more), else grass shows between their layers
    for k in range(-7, 8):
        if k % 2:
            G.append(flat('stripe', '#80CF4A', [(-80, 9 * k - 4.5), (80, 9 * k - 8.5), (80, 9 * k + 0.5), (-80, 9 * k + 4.5)], 0.006))
    r = random.Random(11)
    if kind in ('ramp', 'air'):
        G += [flat('bank', '#F2CE8B', wob(0, 41.5, 27, 25.4), 0.012), flat('pond2', '#A9ECEA', wob(0, 41.5, 26.2, 24.4), 0.018), flat('pond', '#5CCDE4', wob(0, 41.5, 25.2, 23.4), 0.024)]
        t0, t1 = -90, 0.1
        G.append(flat('foot', '#F9DDA6', [(-3.2, 0), (3.2, 0), (3.2, 3.4), (-3.2, 3.4)], 0.01))
        spots = [(12, -2, 'tree'), (17, 6, 'pine'), (12.5, 13, 'tree'), (22, 14, 'tree'), (30, 22, 'pine'), (31, 34, 'tree'), (27, 52, 'pine'), (-30, 30, 'tree'), (-31, 44, 'pine'), (-22, 64, 'tree'),
                 (18, 66, 'tree'), (28, 64, 'pine'), (-34, 58, 'tree'), (24, -6, 'pine'), (30, 3, 'tree'), (-11, -13, 'tree'), (11.5, -14, 'pine'), (-13, -30, 'pine'), (13, -28, 'tree'), (37, 12, 'pine'),
                 (-24, 16, 'pine'), (-20, 24, 'tree'), (-9.5, 69, 'pine'), (10, 70, 'pine')]
        small = [(8.2, 1, 'bush'), (9.0, 7.5, 'rock'), (8.4, 15.5, 'bush'), (-8.6, 15.8, 'rock'), (-8.0, 4.0, 'flowers'), (7.0, 4.2, 'flowers'), (-7.6, 12.8, 'bush'), (13, 18.5, 'rock'), (-14, 20.5, 'bush'), (-5.2, -3.0, 'flowers')]
    elif kind == 'rock':
        t0, t1 = 15.0, 90
        spots = [(12, 15, 'birch'), (17.5, 9.5, 'pine'), (21, 2, 'pine'), (-22, 0, 'pine'), (-20, -9, 'pine'), (21, -8, 'tree'), (9, 24, 'pine'), (15, 27, 'tree'),
                 (7.4, 34, 'birch'), (-7.6, 36, 'pine'), (-12, 40, 'tree'), (12.5, 42, 'pine'), (24, 18, 'pine'), (-25, 17, 'tree'), (20, 38, 'pine'), (-21, 38, 'pine'), (-26, -18, 'pine'), (25, -20, 'pine')]
        small = [(5.4, 15, 'bush'), (-5.0, 16.4, 'fern'), (4.6, 19, 'flowers'), (-5.2, 21, 'shrooms'), (5.0, 24, 'fern')]
        r2 = random.Random(9)
        for x, y, n, s, t, z in ((-9.2, -5.6, 'hut', 1.35, 146, SH), (9.0, -5.4, 'pine', 1.15, 0, SH), (11.2, -8.5, 'pine', 1.3, 40, SH), (8.0, -10, 'tree', 1.2, 90, SH), (-7.0, -12, 'pine', 1.3, 0, SH), (-12.0, -11, 'tree', 1.25, 0, SH),
                                 (6.8, -2.4, 'bush', 1.2, 0, SH), (-6.7, -1.6, 'flowers', 1.3, 180, SH), (11.4, 1.0, 'birch', 1.05, 0, 4.0), (-12.0, 2.6, 'bush', 1.5, 0, 4.0), (6.9, 3.6, 'fern', 1.3, 0, 4.0), (-7.2, 3.8, 'flowers', 1.3, 180, 4.0),
                                 (12.6, 5.0, 'fern', 1.4, 0, 1.95), (-7.0, 7.9, 'fern', 1.3, 60, 1.95), (-12.4, 6.2, 'bush', 1.3, 0, 1.95), (7.0, 7.9, 'bush', 1.1, 0, 1.95)):
            G.append(scenery(n, x, y, s, t, z))
    else:
        t0, t1 = -60, 60 if kind == 'gate' else -200
        spots = [(-13, 6, 'tree'), (13.5, 4, 'pine'), (17, 12, 'tree'), (-18, 13, 'pine'), (-10.5, 17, 'pine'), (11, 19, 'tree'), (-15, 27, 'tree'), (16, 29, 'pine'), (24, 20, 'pine'), (-25, 22, 'tree'), (-6.6, 24, 'birch'), (6.8, 27, 'birch'),
                 (8.5, 34, 'pine'), (-8.5, 37, 'tree'), (27, 6, 'tree'), (-27, 7, 'pine'), (14.5, -14, 'tree'), (13, -26, 'pine'), (32, 32, 'tree'), (-32, 34, 'pine')]
        small = [(-8.6, 1.0, 'bush'), (8.4, 0.6, 'bush'), (-7.6, -0.9, 'flowers'), (7.7, -0.8, 'flowers'), (10.5, -4, 'rock'), (-10, 9, 'rock'), (9.5, 10, 'bush'), (-9, 13, 'bush')]
        if kind == 'isle':
            spots += [(0, 15, 'tree'), (4.5, 12, 'pine'), (-5, 12.5, 'tree'), (-1.5, 25, 'pine')]
            small = [(-9.6, 3.0, 'bush'), (9.4, 3.6, 'bush'), (-8.9, -1.4, 'flowers'), (8.7, -1.0, 'flowers'), (10.5, 0.5, 'rock')]
    for x, y, n in spots:
        G.append(scenery(n, x, y, r.uniform(1.5, 2.0) if n != 'pine' else r.uniform(1.6, 2.2), r.uniform(0, 360)))
    for x, y, n in small:
        G.append(scenery(n, x, y, r.uniform(1.3, 1.8), r.uniform(-40, 40)))
    if kind != 'isle':
        G.append(flat('trail', '#F9DDA0', [(-TRAIL, t0), (TRAIL, t0), (TRAIL, t1), (-TRAIL, t1)], 0.03))
        for sx in (-1, 1):
            G.append(T.to_object(tube([(sx * (TRAIL + 0.27), t0, 0.02), (sx * (TRAIL + 0.27), (t0 + t1) / 2, 0.02), (sx * (TRAIL + 0.27), t1 - 0.4, 0.02)], 0.27, 10).look("cream", h=0.62, ao=0), 'edge', sc.collection))
    return G


pitch = lambda y: math.degrees(math.atan(1.8 * RH / RL * (y / RL) ** 0.8))
flight = lambda u: 5.2 - 2.0 * u + 4 * 8.575 * u * (1 - u)                              # the big jump, right answer (COURSE.json v1)
CLIP = lambda n: int(sum(bpy.data.actions[n].frame_range) / 2)                         # the middle of a clip
PIECES = {
    # name: builder, ground, main view (eye, at, fov), Foxino (x, y, z, pitch, turn, clip, frame), rider's view: y of Foxino or None
    'ramp1': (ramp1, 'ramp', ((-19.5, -8.5, 8.6), (0.6, 9.4, 3.3), 34), (0, 8.2, rh(8.2), pitch(8.2), 0, 'pedal', 6), -11),
    'ramp2': (ramp2, 'ramp', ((-19.5, -8.5, 8.6), (0.6, 9.4, 3.3), 34), (0, 8.2, rh(8.2), pitch(8.2), 0, 'pedal', 6), -11),
    'ring': (ring, 'air', ((-6.5, 14.5, 12.6), (0.5, 32, 12.3), 46), (0, 27.6, flight(0.24), 6, 0, 'trick_superman', CLIP('trick_superman')), None),
    'gate1': (gate1, 'gate', ((-9.5, -23.5, 5.2), (0, 0, 4.1), 30), (0.4, -4.2, 0.03, 0, 0, 'cheer', 20), -22),
    'gate2': (gate2, 'gate', ((-9.5, -23.5, 5.2), (0, 0, 4.1), 30), (0.4, -4.2, 0.03, 0, 0, 'cheer', 20), -22),
    'rock': (rock, 'rock', ((-23, 26, 11.5), (0.2, 1.2, 4.0), 36), (0, 6.6, sz(6.6) + 0.12, -math.degrees(math.atan(6 * SH * 0.4067 * 0.5933 / SL)), 0, 'pedal', 6), -7.0),
    'stand': (stand, 'isle', ((-9.5, -21.0, 5.6), (0, 1.0, 1.9), 31), (-1.0, -4.8, 0.02, 0, 70, 'pedal', 6), None),
    'podium': (podium, 'isle', ((-3.2, -11.5, 3.3), (0, 0, 1.3), 25), (0, 0.0, 1.31, 0, 165, 'cheer', 20), None),
    'hills': (None, 'gate', ((0, -26.0, 3.4), (0, -14, 3.0), 50), (0, -18.5, 0.03, 0, 0, 'pedal', 6), None),
}
only = (arg('only') or ','.join(PIECES)).split(',')
views = arg('views', 'main,ride').split(',')
cam = co = None
if not DRY:
    os.makedirs(OUT, exist_ok=True)
    w = bpy.data.worlds.new('toy')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N = lambda t: nt.nodes.new(t)
    out, mixs, lp, amb, sky, ramp, sep, tc = (N('ShaderNodeOutputWorld'), N('ShaderNodeMixShader'), N('ShaderNodeLightPath'), N('ShaderNodeBackground'), N('ShaderNodeBackground'),
                                              N('ShaderNodeValToRGB'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeTexCoord'))
    amb.inputs[0].default_value = (*T.s2l(T.hexrgb('#C4BEF2')), 1)
    amb.inputs[1].default_value = 0.62
    L = nt.links.new
    L(tc.outputs['Generated'], sep.inputs[0]), L(sep.outputs['Z'], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.02, (*T.s2l(T.hexrgb('#CFEFE6')), 1)
    e[1].position, e[1].color = 0.42, (*T.s2l(T.hexrgb('#7FD6FF')), 1)
    L(ramp.outputs[0], sky.inputs[0]), L(lp.outputs['Is Camera Ray'], mixs.inputs[0]), L(amb.outputs[0], mixs.inputs[1]), L(sky.outputs[0], mixs.inputs[2]), L(mixs.outputs[0], out.inputs[0])
    su = bpy.data.lights.new('sun', 'SUN')
    su.energy, su.color, su.angle = 2.9, T.s2l(T.hexrgb('#FFF1CF')), math.radians(6)
    so = bpy.data.objects.new('sun', su)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(45), 0, math.radians(-35))
    cam = bpy.data.cameras.new('cam')
    co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co)
    sc.camera = co
    cam.sensor_fit = 'VERTICAL'
    cam.clip_end = 900
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 92

FAR = hills()
FAR.visible_shadow = False
grounds = {}
for name in only:
    fn, kind, (eye_, at_, fov), F, ry = PIECES[name]
    obs = []
    if fn:
        obs = [T.to_object(fn(), name, sc.collection)]
        ob = obs[0]
        P = [v.co for v in ob.data.vertices]
        size = [round(max(v[i] for v in P) - min(v[i] for v in P), 2) for i in range(3)]
        print('PIECE', name, 'tris', len(ob.data.polygons), 'size', size, 'top', round(max(v.z for v in P), 2))
        for m in ob.data.materials:
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Roughness'].default_value = 0.5
            if m.name == 'M_ToyGlow':
                b.inputs['Emission Strength'].default_value = 1.0
                m.node_tree.links.new([n for n in m.node_tree.nodes if n.type == 'VERTEX_COLOR'][0].outputs['Color'], b.inputs['Emission Color'])
        if name.startswith('ramp'):                                                    # room for the camera beside and above the deck
            for up in (1.0, 2.0):
                print('PIECE', name, 'free half width', up, 'm over the deck:', round(min(abs(v.x) for v in P if v.z > rh(v.y) + up), 2))
        if name.startswith('gate'):
            print('PIECE', name, 'free half width under 5.5 m:', round(min(abs(v.x) for v in P if v.z < 5.5), 2),
                  'lowest point over the trail:', round(min(v.z for v in P if abs(v.x) < 4), 2))
        if name == 'podium':
            for x, h, r in STUMPS:
                print('PIECE podium stump x', x, 'highest over the top', round(max(v.z for v in P if math.hypot(v.x - x, v.y) < r * 0.9), 3), 'front free to y', round(min(v.y for v in P if abs(v.x - x) < 0.85), 2))
            print('PIECE podium 4th spot, nearest', round(min(math.hypot(v.x - 3.35, v.y + 0.75) for v in P), 2), 'width', round(min(v.x for v in P), 2), round(max(v.x for v in P), 2))
        if name == 'rock':
            print('PIECE rock steepest', round(math.degrees(math.atan(1.5 * SH / SL)), 1), 'deg; free half width 1 m over the slab',
                  round(min(abs(v.x) for v in P if -6 < v.y < 17 and sz(v.y) + 1.0 < v.z < sz(v.y) + 4.5), 2))
        if name == 'ring':
            print('PIECE ring hole', round(min(math.hypot(v.x, v.z) for v in P), 2), 'outside', round(max(math.hypot(v.x, v.z) for v in P), 2))
            ob.location = (0, 16 + 48 * 0.3, flight(0.3) + 0.9)
            o2 = bpy.data.objects.new('ring2', ob.data)
            sc.collection.objects.link(o2)
            o2.location = (0, 16 + 48 * 0.55, flight(0.55) + 0.9)
            obs.append(o2)
    if DRY:
        continue
    if kind not in grounds:
        grounds[kind] = ground(kind)
    for k, G in grounds.items():
        for o in G:
            o.hide_render = k != kind
    so.rotation_euler = (math.radians(45), 0, math.radians(-35 if name != 'rock' else -125))      # (seen from the other side: the sun goes along)
    if 'main' in views:
        fox(*F)
        shoot(f'{OUT}/{name}-main.jpg', eye_, at_, fov, 1000, 640)
    if 'ride' in views and ry is not None:                                             # what he sees on a phone
        so.rotation_euler = (math.radians(45), 0, math.radians(-35))
        z = SH + 0.12 if name == 'rock' else 0.03
        fox(0, ry, z)
        shoot(f'{OUT}/{name}-ride.jpg', (0, ry - 5.4, z + 2.7), (0, ry + 6, z + 1.3), 56, 480, 854)
    for o in obs:
        o.hide_render = True
print('ROUGH_DONE')
