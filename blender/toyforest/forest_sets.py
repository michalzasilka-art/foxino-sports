"""Toy Trail, the set pieces of the forest (Blender B): rings, podium, bunting, log stand with fans, start gate, start clearing, finish gate, big ramp.

  blender -b --factory-startup --threads 4 -P forest_sets.py -- --lib <folder with Blender C's toy_lib.py> --out <folder> [--only ring,podium]
-> <out>/sets-kit-full.glb   every piece with _LOD1 and _LOD2 (own nodes, origin at the bottom centre; the rings: in the middle of the hoop)
   <out>/kit.json            triangles, sizes, soft shadow, from where the light versions start, where the plates are

Blender axes: x right, y away, z up; the front (-y, glTF +z) looks at the rider who comes. Numbers: COURSE.json version 3 (Coder 2).
"""
import json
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
sys.path.insert(0, arg('lib', os.path.join(HERE, '..', 'toy')))
sys.path.insert(0, HERE)
import start_rock                                                                      # noqa: E402
import toy_lib as T                                                                    # noqa: E402
from toy_lib import Geo, extrude, geodesic, lathe, rbox, round_outline, sstep, tube    # noqa: E402

V3 = Vector
T.RAMPS.update({
    "b_acorn": ("#FFCB7E", "#E0964A", "#A85A50", "#64304C"),
    "b_gold": ("#FFE573", "#FFC928", "#E8933A", "#9A4A5A"),
    "b_glow": ("#FFFFF0", "#FFF3B0", "#FFE27A", "#F2B84A"),
    "b_hole": ("#6A4238", "#4A2C34", "#35203A", "#241632"),
    "b_moss": ("#B4E565", "#62BE50", "#2F8E6E", "#1C5C68"),
    "b_skin": ("#FFE3BE", "#F8C493", "#D98C74", "#8A5068"),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}

LIMIT = {                                                     # triangles close / middle / far (COURSE-NOTES.md; the small things: my own)
    "Ring_big_1": (700, 320, 135), "Ring_big_2": (700, 320, 135), "podium": (1100, 500, 150), "bunting": (220, 125, 45), "log_stand": (930, 460, 90), "log_stand_fans_a": (260, 110, 32), "log_stand_fans_b": (265, 110, 32),
    "start_gate": (900, 400, 120), "firewood": (490, 220, 50), "chop_block": (170, 80, 30), "bench": (150, 70, 40), "lantern": (225, 125, 40), "bike_rack": (720, 340, 100),
    "finish_gate": (818, 400, 150), "big_ramp": (2000, 900, 250), "start_rock": (1800, 700, 260)}
WALL = "M_ToyWood"


# ------------------------------------------------------------------ helpers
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


def saw(c, d, r, n, dome=0.05, rings=False, phase=0.0, ao=0.25):
    """the light sawn end of a log: slightly domed; rings = one darker year ring (colour only)"""
    g = Geo()
    q = lambda k: V3((math.cos(phase + math.tau * k / n), math.sin(phase + math.tau * k / n), 0))
    rows = [[g.v(q(k) * r, q(k) * 0.35 + V3((0, 0, 1))) for k in range(n)]]
    g.look("sand", h=0.80, ao=ao)
    if rings:
        for a, b, h in ((0.72, 0.52, 0.30), (0.52, 0.0, 0.86)):
            z = dome * r
            k_ = Geo()
            o = [k_.v(q(k) * r * a + V3((0, 0, z * (0.5 if b else 0.8))), (0, 0, 1)) for k in range(n)]
            g2 = [g.v(q(k) * r * a + V3((0, 0, z * 0.5)), (0, 0, 1)) for k in range(n)] if a == 0.72 else None
            if g2:
                g.strip(rows[0], g2)
                g.look("sand", h=0.80, ao=ao)
            if b:
                k_.strip(o, [k_.v(q(k) * r * b + V3((0, 0, z * 0.8)), (0, 0, 1)) for k in range(n)])
            else:
                k_.fan(k_.v((0, 0, z), (0, 0, 1)), o)
            g.add(k_.look("sand", h=h, ao=0.0))
    elif n > 6:
        g.fan(g.v((0, 0, dome * r), (0, 0, 1)), rows[0])
    else:
        g.poly(rows[0])
    g.look("sand", h=0.80, ao=ao)
    return aim(g, c, d) if d else g


def log(p0, p1, r, n, ramp="wood", taper=1.0, ends=(1, 1), z=None, ao=0.7, rings=False, foot=0.0):
    """a round log with light sawn ends; standing ones may get a wider foot with roots (foot = how much wider)"""
    p0, p1 = V3(p0), V3(p1)
    d = p1 - p0
    L = d.length
    d.normalize()
    lie = abs(d.z) < 0.5
    prof = [(r, 0), (r * taper, L)] if not foot else [(r * (1 + foot), 0), (r * 1.03, min(L * 0.4, r * 1.7)), (r * taper, L)]
    g = lathe(prof, n)
    if foot:                                                  # every second point of the lowest ring is a root
        g.deform(lambda p: (lambda w: (p.x * w, p.y * w, p.z))(1 + 0.16 * (1 - sstep(0.0, r, p.z)) * math.cos(n // 2 * math.atan2(p.y, p.x))))
    aim(g, p0, d)
    if lie:
        c = lambda p: p0 + d * (V3(p) - p0).dot(d)
        g.look(ramp, ao=ao, fn=lambda p, q, h, k: (ramp, 0.48 + 0.36 * q.z, k))
    else:
        z0, z1 = z or (p0.z, p1.z)
        g.look(ramp, z0 - 0.08 * (z1 - z0), z1, ao=ao)
    ph = 0.0
    M = V3(d).to_track_quat('Z', 'Y').to_matrix()
    for on, p, s, q in ((ends[0], p0, -1, r), (ends[1], p1, 1, r * taper)):
        if on:                                                # (the ring of the sawn end lies exactly on the ring of the body)
            c = saw(None, None, q, n, rings=rings)
            if s < 0:
                c.V = [V3((v.x, v.y, -v.z)) for v in c.V]
                c.N = [V3((v.x, v.y, -v.z)) for v in c.N]
                c.F = [(a, e, b) for a, b, e in c.F]
            c.V = [M @ v + p for v in c.V]
            c.N = [M @ v for v in c.N]
            g.add(c)
    return g


def leaf(p, d, L, w, ramp="leaf", roll=0.0, h=0.7):
    """a plump leaf, closed all round: 8 triangles"""
    g = Geo()
    b, t = g.v((0, 0, 0), (0, 0, -1)), g.v((0, 0, L), (0, 0, 1))
    l_, r_ = g.v((-w / 2, 0, L * 0.45), (-1, 0, 0)), g.v((w / 2, 0, L * 0.45), (1, 0, 0))
    for s in (-1, 1):
        m = g.v((0, s * w * 0.17, L * 0.42), (0, s, 0))
        for a, c in ((b, l_), (l_, t), (t, r_), (r_, b)):
            g.tri(a, c, m)
    return aim(g, p, d, roll).look(ramp, h=h, ao=0.3)


def hoop(R, r, n, k, ramp, wind=0.0, amp=0.0, ph=0.0, **o):
    """a closed ring in the x-z plane; amp and wind: it winds round the middle line"""
    g, rows = Geo(), []
    P = [V3(((R + amp * math.cos(wind * a + ph)) * math.cos(a), amp * math.sin(wind * a + ph), (R + amp * math.cos(wind * a + ph)) * math.sin(a))) for a in (math.tau * i / n for i in range(n))]
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]).normalized()
        u = V3((p.x, 0, p.z))
        u = (u - t * t.dot(u)).normalized()
        w = t.cross(u)
        rows.append([g.v(p + (u * math.cos(q) + w * math.sin(q)) * r, u * math.cos(q) + w * math.sin(q)) for q in (math.tau * j / k for j in range(k))])
    for i in range(n):
        g.strip(rows[i], rows[(i + 1) % n])
    return g.look(ramp, **o)


def bar(outline, x0, x1, ends=(1, 1)):
    """an outline [(y, z, ny, nz)] pulled along x, closed at the ends"""
    g = Geo()
    a, b = ([g.v((x, y, z), (0, ny, nz)) for y, z, ny, nz in outline] for x in (x0, x1))
    g.strip(a, b)
    for on, x, s in ((ends[0], x0, -1), (ends[1], x1, 1)):
        if on:
            g.poly([g.v((x, y, z), (s, 0, 0)) for y, z, _, _ in outline])
    return g


def pennant(p, yaw, size, ramp, dip=0.0):
    """a cloth triangle: 8 triangles"""
    s = size
    o = [(-s * 0.46, 0.0), (0, -s), (s * 0.46, 0.0)]
    g = extrude([(u, v, *q) for (u, v), q in zip(o, ((-0.7, 0.7), (0, -1), (0.7, 0.7)))], 0.06, 0.0, back=True, tilt=0.25)
    g.move((0, -0.03, 0), rot=(0, dip, 0)).move(p, rot=(0, 0, yaw)).look(ramp, h=0.66, ao=0.0)
    return g


def garland(p0, p1, sag, n, size, seg=8, k=3, first=0):
    """a rope with cloth triangles, one plain colour each"""
    p0, p1 = V3(p0), V3(p1)
    at = lambda t: p0.lerp(p1, t) - V3((0, 0, sag * 4 * t * (1 - t)))
    g = tube([at(i / seg) for i in range(seg + 1)], 0.04, k, dome=False).look("cream", h=0.6, ao=0)
    yaw = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x))
    for i in range(n):
        t = (i + 0.5) / n
        s = at(t + 0.01) - at(t - 0.01)
        g.add(pennant(at(t), yaw, size, ("coral", "cream", "sky")[(i + first) % 3], -math.degrees(math.atan2(s.z, math.hypot(s.x, s.y)))))
    return g


def acorn(l, nut="b_acorn", capr="bark"):
    """an acorn standing on its tip, 1.25 high"""
    n = (12, 8, 5)[l]
    if l < 2:
        g = lathe([(0, 0), (0.17, 0.11), (0.34, 0.34), (0.36, 0.60), (0.32, 0.74)] if l == 0 else [(0, 0), (0.33, 0.33), (0.34, 0.74)], n).look(nut, 0.0, 0.95, ao=0.3)
        g.add(lathe([(0.32, 0.68), (0.46, 0.72), (0.42, 0.90), (0.22, 1.03), (0, 1.06)] if l == 0 else [(0.33, 0.68), (0.46, 0.76), (0, 1.06)], n).look(capr, 0.55, 1.1, ao=0.3))
        g.add(tube([(0, 0, 1.0), (0.06, 0, 1.22)], [0.07, 0.05], (5, 4)[l]).look(capr, h=0.6, ao=0.1))
    else:
        g = lathe([(0, 0), (0.40, 0.5), (0.42, 0.78), (0, 1.1)], n).look(nut, 0.0, 0.95, ao=0.0)
    return g


def pebble(sx, sy, sz, l=0):
    """a rounded boulder"""
    pl = [((1, 0, 0.16), sx / 2), ((-1, 0, 0.22), sx / 2), ((0, 1, 0.18), sy / 2), ((0, -1, 0.20), sy / 2), ((0.08, -0.06, 1), sz), ((0, 0, -1), 0.04)]
    if l == 0:
        pl.append(((0.75, -0.75, 0.80), 0.40 * (sx + sz) / 1.5))
    g = T.rpoly(pl, 0.13 * min(sx, sy, sz) / 0.6, 1, skip=[5], tilt=0.16)
    return g.look("stone", 0.0, sz * 1.05, ao=0.7, fn=lambda p, n, h, d: ("stone", h + 0.10 * sstep(0.55, 0.95, n.z), d))


def cage(l, z=0.0):
    """a lantern hanging from the point (0, 0, 0)"""
    n = (8, 6, 4)[l]
    g = Geo()
    if l < 2:
        g.add(tube([(0, 0, 0), (0, 0, -0.16)], 0.03, 3, dome=False).look("bark", h=0.5, ao=0))
    q = lathe([(0.20, -0.62), (0.235, -0.42), (0.17, -0.27)] if l == 0 else [(0.21, -0.62), (0.18, -0.27)], n).look("b_glow", h=0.7, ao=0, mat="M_ToyGlow")
    g.add(lathe([(0.0, -0.13), (0.31, -0.30), (0.30, -0.34)][::-1] if l < 2 else [(0.30, -0.32), (0.0, -0.13)], n).look("bark", h=0.62, ao=0))
    g.add(lathe([(0.0, -0.73), (0.27, -0.70), (0.28, -0.62), (0.17, -0.60)] if l == 0 else [(0.0, -0.73), (0.28, -0.66), (0.17, -0.60)], n).look("bark", h=0.5, ao=0))
    return g.add(q)


def board(w, h, r, depth, ramp, z, y, n=1, val=0.75, back=True):
    """a flat plate standing on z, its front at y"""
    o = round_outline([(-w / 2, z), (w / 2, z), (w / 2, z + h), (-w / 2, z + h)], r, n)
    g = extrude(o, depth, 0.03, tilt=0.02)
    if back:
        g.poly([g.v((u, depth, v), (0, 1, 0)) for u, v, _, _ in o])
    return g.move((0, y, 0)).look(ramp, h=val, ao=0.1)


# ------------------------------------------------------------------ rings over the pond
def ring_big(l, turn=0):
    """a hoop of two bent branches wound round each other, tufts of leaves; the light stripe runs along the inside. Hole 4.2 m, outside 5.2 m. turn: where the leaves of the second ring sit"""
    g = Geo()
    n = (24, 15, 11)[l]
    g.add(hoop(4.71, 0.25, n, (5, 4, 3)[l], "wood", z0=-5.4, z1=5.4, ao=0.35))
    if l < 2:
        g.add(hoop(4.74, 0.13, (36, 15)[l], 3, "bark", wind=(6, 3)[l], amp=0.27, z0=-5.4, z1=5.4, ao=0.2))
    s, rows = Geo(), []
    q = 4.225 / math.cos(math.pi / n)                         # (the middle of each straight piece keeps the hole at 4.2 m)
    prof = ((4.60, -0.17, -0.6), (q, 0.0, 0.0), (4.60, 0.17, 0.6))
    for i in range(n):                                        # the stripe: a low roof along the inner side
        a = math.tau * i / n
        c, q = math.cos(a), math.sin(a)
        rows.append([s.v((R * c, y, R * q), (-c, ny * 1.4, -q)) for R, y, ny in prof])
    for i in range(n):
        s.strip(rows[i], rows[(i + 1) % n], closed=False)
    g.add(s.look("b_glow", h=0.8, ao=0, mat="M_ToyGlow"))
    k = 0
    for i in range((6, 3, 3)[l]):                             # leaves: where the branch bends
        a = math.radians(90) + math.tau * i / (6, 3, 3)[l] + 0.16 + math.radians(turn)
        for j, (t, L) in enumerate(((-0.95, 0.62), (0.0, 0.52), (0.95, 0.60))[:(3, 2, 1)[l]]):
            if k == 17:
                break
            k += 1
            b = a + (j - 1) * 0.06
            r = 4.71 * math.cos(math.pi / n) / math.cos(b % (math.tau / n) - math.pi / n) + (0.11, 0.10, 0.06)[l]      # on the branch, which is straight between its corners
            g.add(leaf((r * math.cos(b), -0.06, r * math.sin(b)), (math.cos(a + t * 1.05), -0.55, math.sin(a + t * 1.05)), (L + 0.08) * (1, 1.2, 1.5)[l], 0.36 * (1, 1.2, 1.6)[l], ("leaf", "young", "leaf2")[(i + j) % 3], roll=15 * (j - 1), h=0.68))
    return g


# ------------------------------------------------------------------ podium (Coder 3's numbers, 22 Dec): x, top, radius; 4th: on the grass at x 3.35, y -0.75
STUMPS = ((0, 1.30, 0.98), (-1.95, 0.92, 0.88), (1.95, 0.62, 0.88))


def podium(l):
    """three stumps with level tops; the front of each stays free for the name plate; a gold acorn on the grass at the left"""
    g = Geo()
    n = (18, 10, 6)[l]
    for i, (x, h, r) in enumerate(STUMPS):
        prof = [(r * 1.02, 0), (r, 0.22), (r, h - 0.07), (r * 0.95, h)] if l == 0 else [(r * 1.02, 0), (r, h - 0.06), (r * 0.96, h)] if l == 1 else [(r, 0), (r * 0.98, h)]
        g.add(lathe(prof, n).move((x, 0, 0)).look("bark", -0.25, h + 0.35, ao=0.6))
        R = lambda k, q: [k.v((x + r * q * math.cos(math.tau * j / n), r * q * math.sin(math.tau * j / n), h), (0, 0, 1)) for j in range(n)]
        for a, b, val in ((((0.95, 0.96)[l], 0.70, 0.86), (0.70, 0.55, 0.36), (0.55, 0.0, 0.86)) if l < 2 else ((0.98, 0.0, 0.8),)):    # the year ring: colour only, all at one height
            k = Geo()
            o = R(k, a)
            if b:
                k.strip(o, R(k, b))
            else:
                k.fan(k.v((x, 0, h), (0, 0, 1)), o)
            g.add(k.look("sand", h=val, ao=0.0))
        if l == 0:                                            # roots, behind and in the gaps
            for a in ((90,), (125, 65), (55, 115))[i]:
                d = V3((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
                g.add(tube([V3((x, 0, 0.46)) + d * r * 0.88, V3((x, 0, 0.17)) + d * r * 1.10, V3((x, 0, -0.02)) + d * r * 1.42], [0.13, 0.19, 0.08], 5, dome=False).look("bark", -0.1, h, ao=0.6))
    g.add(place(acorn(l, "b_gold", "bark"), (-3.35, 0.0, 0.03 if l < 2 else -0.04), (4, -7, 0), 0.95))
    if l < 2:
        for k in range((5, 3)[l]):
            a = math.tau * k / (5, 3)[l] + 0.3
            g.add(leaf((-3.35, 0.0, 0.06), (math.cos(a), math.sin(a), 0.28), 0.72, 0.42, ("leaf", "b_moss")[k % 2], h=0.7))
    return g


# ------------------------------------------------------------------ the bike park
def bunting(l):
    """6 m of cloth triangles between two posts"""
    g = Geo()
    n = (7, 5, 3)[l]
    for x in (-3.0, 3.0):
        g.add(log((x, 0, -0.05), (x, 0, 3.15), 0.13, n, ends=(0, l == 2), taper=0.9))
        if l < 2:
            g.add(lathe([(0.10, 3.12), (0.20, 3.22), (0.17, 3.38), (0, 3.45)] if l == 0 else [(0.10, 3.10), (0.19, 3.16), (0, 3.45)], n).move((x, 0, 0)).look("coral", h=0.7, ao=0.0))
    return g.add(garland((-3.0, 0, 3.05), (3.0, 0, 3.05), 0.45, (8, 6, 3)[l], (0.62, 0.74, 1.1)[l], (8, 4, 1)[l], 3))


ROWS = ((0.0, 0.62), (1.08, 1.18), (2.16, 1.74))              # log stand: y and seat height of the three rows


def cowbell(l):
    """a big blue-grey cowbell on a coral strap, hanging from (0, 0, 0)"""
    g = lathe([(0, -0.90), (0.36, -0.92), (0.31, -0.50), (0.18, -0.22), (0, -0.20)] if l == 0 else [(0, -0.90), (0.36, -0.92), (0, -0.20)], (8, 5)[l]).look("slate2", -1.1, -0.1, ao=0.0)
    g.deform(lambda p: (p.x, p.y * 0.72, p.z))
    if l == 0:
        g.add(T.ellipsoid(0, 0, -0.93, 0.09, "slate") if hasattr(T, "ellipsoid") else lathe([(0, -1.02), (0.09, -0.95), (0, -0.88)], 5).look("slate", h=0.5, ao=0))
    return g.add(tube([(0, 0, 0.06), (0, 0, -0.24 if l == 0 else -0.45)], 0.06, 3, dome=False).look("coral", h=0.65, ao=0))


def log_stand(l):
    """LOG STAND, 9.6 m long: three rows of split logs on stacked round logs, a coral and cream runner, cloth triangles over the back"""
    g = Geo()
    W, n = 4.8, (6, 6, 4)[l]
    if l < 2:
        for x in ((-4.0, 0.0, 4.0) if l == 0 else (-4.0, 4.0)):    # the logs it stands on: the ends make steps
            for q in range(3):
                g.add(log((x, ROWS[q][0] - 0.50, 0.27 + 0.56 * q - 0.02), (x, 2.75, 0.27 + 0.56 * q - 0.02), 0.27, n - (l == 1), ends=(1, 1)))
    else:
        g.add(rbox(9.0, 2.9, 1.0, 0.0, skip="b").move((0, 1.2, 0)).look("bark", h=0.35, ao=0))
    for i, (y, z) in enumerate(ROWS):
        up = [(y + 0.44, z, 0.35, 1), (y - 0.44, z, -0.35, 1)]
        arc = [(y - 0.46, z - 0.06, -1, 0.1), (y - 0.30, z - 0.28, -0.75, -0.65), (y + 0.30, z - 0.28, 0.75, -0.65), (y + 0.46, z - 0.06, 1, 0.1)] if l == 0 else [(y - 0.45, z - 0.05, -1, 0.1), (y, z - 0.32, 0, -1), (y + 0.45, z - 0.05, 1, 0.1)] if l == 1 else [(y, z - 0.35, 0, -1)]
        up = up if l < 2 else [(y + 0.44, z, 1, 0.5), (y - 0.44, z, -1, 0.5)]
        s = bar(up + arc, -W, W)
        s.look("wood", ao=0.4, fn=lambda p, q, h, d: ("sand", 0.75, d * 0.5) if abs(q.x) > 0.9 else ("wood", 0.55 + 0.25 * q.z, d))
        g.add(s)
        m = (7, 4, 0)[l]
        for k in range(m):                                    # the runner: every second field in coral
            a, b = -W + 0.35 + (2 * W - 0.7) * k / m, -W + 0.35 + (2 * W - 0.7) * (k + 1) / m
            c = Geo()
            P = [(y - 0.36, z - 0.01, -1, 0.3), (y - 0.29, z + 0.085, -0.3, 1), (y + 0.29, z + 0.085, 0.3, 1), (y + 0.36, z - 0.01, 1, 0.3)]
            r0, r1 = ([c.v((x, yy, zz), (0, ny, nz)) for yy, zz, ny, nz in P] for x in (a, b))
            c.strip(r0, r1, closed=False)
            for on, x, r_, sg in ((k == 0, a, r0, -1), (k == m - 1, b, r1, 1)):
                if on:
                    c.poly([c.v(c.V[q], (sg, 0, 0)) for q in r_])
            g.add(c.look("coral" if (k + i) % 2 else "cream", h=0.72, ao=0.0))
    top = 3.75
    for x in ((-4.62, 0, 4.62) if l < 2 else (-4.62, 4.62)):
        g.add(log((x, 2.98, 0), (x, 2.98, top), 0.17, (6, 4, 3)[l], ends=(0, l == 2), taper=0.9))
        if l < 2:
            g.add(lathe([(0.13, top - 0.05), (0.24, top), (0.20, top + 0.15), (0, top + 0.24)] if l == 0 else [(0.13, top - 0.05), (0.24, top), (0, top + 0.22)], (6, 4)[l]).move((x, 2.98, 0)).look("coral", h=0.7, ao=0))
    if l < 2:
        for sx in (-1, 1):                                    # a cowbell at each end, to ring when he comes
            c = [(sx * 5.30, 0.30, -0.02), (sx * 5.34, 0.30, 2.15), (sx * 5.30, 0.02, 2.55), (sx * 5.26, -0.42, 2.58)]
            g.add(tube(c if l == 0 else [c[0], c[1], c[3]], [0.16, 0.14, 0.12, 0.10] if l == 0 else [0.16, 0.14, 0.10], (6, 3)[l], dome=l == 0).look("bark", -0.2, 2.8, ao=0.3))
            g.add(place(cowbell(l), (sx * 5.27, -0.32, 2.50), (0, sx * 5, 0)))
    for k, (a, b) in enumerate(((-4.62, 0), (0, 4.62)) if l < 2 else ((-4.62, 4.62),)):
        g.add(garland((a, 2.98, top - 0.15), (b, 2.98, top - 0.15), 0.38, (6, 3, 4)[l], (0.62, 0.86, 1.1)[l], (6, 3, 1)[l], 3, first=k))
    return g


FANS = [(-3.9, 0, "sky", "coral", 1), (-1.75, 0, "coral", "cream", 0), (0.55, 0, "lime", "coral", 0), (3.1, 0, "sky", "lime", 1), (-2.9, 1, "orange", "sky", 0), (-0.55, 1, "sky", "orange", 1),
        (1.75, 1, "coral", "lime", 0), (4.1, 1, "lime", "cream", 1), (-3.6, 2, "lime", "orange", 1), (2.6, 2, "orange", "coral", 0)]


def fans(l, odd):
    """wooden peg people who watch; _a and _b are two groups, so the game can let them hop in turn"""
    g = Geo()
    n = (6, 4, 3)[l]
    for i, (x, r, body, hat, wave) in enumerate(FANS):
        if i % 2 != odd:
            continue
        f, (y, z) = Geo(), ROWS[r]
        f.add(lathe([(0.25, 0.0), (0.12, 0.56)], n, phase=0.4).look(body, h=0.62, ao=0.0))
        if l < 2:
            f.add(lathe([(0.12, 0.50), (0.232, 0.758)], n, phase=0.4).look("b_skin", h=0.7, ao=0.0))
            f.add(lathe([(0.232, 0.758), (0.255, 0.81), (0, 1.0)] if l == 0 else [(0.232, 0.758), (0, 1.0)], n, phase=0.4).look(hat, h=0.75, ao=0.0))
        else:
            f = lathe([(0.27, 0.0), (0, 1.05)], n).look(body, h=0.7, ao=0.0)
        if wave and l == 0:                                   # arms up
            for sx in (-1, 1):
                f.add(aim(lathe([(0.08, 0), (0.07, 0.30), (0, 0.40)], 3), (sx * 0.10, 0, 0.44), (sx * 0.62, -0.1, 0.8)).look("b_skin", h=0.66, ao=0.0))
        s = 0.95 + 0.12 * ((i * 5) % 4) / 3
        g.add(place(f, (x, y - 0.03, z - 0.02), (0, 0, (-14, 9, -4, 12)[i % 4]), s))
    return g


# ------------------------------------------------------------------ start
SUP = 0.0                                                     # (longer trunks, when it has to stand lower)


def start_gate(l):
    """START GATE: two trunks with moss hats, a log across them, a lantern at each side; the cloth is the node StartPlate"""
    g = Geo()
    n = (10, 7, 5)[l]
    X, U = 3.90, SUP
    for sx in (-1, 1):
        g.add(log((sx * X, 0, -0.06), (sx * X, 0, 4.86 + U), 0.42, n, "bark", taper=0.86, ends=(0, 0), foot=0.38 if l < 2 else 0.0, ao=0.5))
        g.add(lathe([(0.30, 4.72), (0.60, 4.70), (0.58, 4.84), (0.34, 5.08), (0, 5.20)] if l == 0 else [(0.30, 4.72), (0.60, 4.74), (0, 5.20)] if l == 1 else [(0.0, 4.72), (0.58, 4.76), (0, 5.20)], n).move((sx * X, 0, U)).look("b_moss", 4.5 + U, 5.3 + U, ao=0.3))
        if l < 2:
            g.add(log((sx * (X - 0.25), 0, 3.95 + U), (sx * (X - 1.02), 0, 4.68 + U), 0.12, (6, 4)[l], ends=(0, 0)))    # braces, over 4 m inside |x| 3.2
            arm = [(sx * (X + 0.28), -0.05, 3.10 + U), (sx * (X + 0.62), -0.16, 3.42 + U), (sx * (X + 0.82), -0.22, 3.36 + U)]
            g.add(tube(arm, [0.10, 0.085, 0.07], (5, 3)[l], dome=l == 0).look("bark", h=0.6, ao=0.0))
            g.add(place(cage(l), (sx * (X + 0.80), -0.21, 3.34 + U), s=1.05))
    g.add(log((-4.40, 0, 4.70 + U), (4.40, 0, 4.70 + U), 0.23, (8, 6, 4)[l]))
    for k in range((9, 4, 0)[l]):                             # a vine along the log
        x = -3.1 + 6.2 * k / (8, 3)[l]
        g.add(leaf((x, 0.0, 4.82 + U), (0.75 * (-1) ** k, -0.30 + 0.3 * (k % 3), 0.34), (0.52, 0.70)[l], (0.28, 0.38)[l], ("leaf", "young", "leaf2")[k % 3], h=0.7))
    return g


def start_plate(l):
    """the cloth for START: cream with a coral edge, tied to the log; its front is flat"""
    g = board(5.0, 0.92, 0.16, 0.05, "coral", 4.01 + SUP, -0.36, val=0.62)
    g.add(board(4.76, 0.70, 0.10, 0.05, "cream", 4.12 + SUP, -0.385, val=0.80, back=False))
    for x in (-2.1, -0.7, 0.7, 2.1):                          # loops over the log
        c = Geo()
        P = [(-0.335, 4.86, -0.7, 0.7), (-0.16, 4.95, -0.4, 1), (0.02, 4.965, 0.05, 1), (0.19, 4.88, 0.7, 0.7), (0.26, 4.70, 1, 0.0)]
        a, b = ([c.v((x + s * 0.11, y, z + SUP), (0, ny, nz)) for y, z, ny, nz in P] for s in (-1, 1))
        c.strip(a, b, closed=False)
        g.add(c.look("coral", h=0.62, ao=0.0))
    g.mat = ["M_ToyCloth"] * len(g.mat)
    return g


def firewood(l):
    """a woodpile between two posts under a small moss roof"""
    g = Geo()
    n = (6, 5, 4)[l]
    if l < 2:
        for j, (m, off) in enumerate(((5, 0.0), (4, 0.5), (5, 0.0), (4, 0.5)) if l == 0 else ((4, 0.0), (3, 0.5), (4, 0.0))):
            q, dz = (0.215, 0.37) if l == 0 else (0.28, 0.48)
            for i in range(m):
                x = (i - (m - 1) / 2) * q * 2.0
                y = 0.06 * ((i * 3 + j * 2) % 3 - 1)
                k = log((x, -0.46 + y, q + dz * j), (x, 0.46, q + dz * j), q * 0.97, n, ("wood", "bark")[(i + j) % 2], ends=(1, 1), ao=0.6)
                g.add(k)
    else:
        g.add(rbox(2.3, 0.95, 1.25, 0, skip="b").look("wood", 0, 1.4, ao=0.0))
    for sx in (-1, 1):
        g.add(log((sx * 1.28, 0.0, -0.02), (sx * 1.28, 0.0, 1.92), 0.11, (6, 4, 3)[l], "bark", ends=(0, 0)))
    for sy in (-1, 1):
        g.add(rbox(3.0, 0.86, 0.13, 0.05 if l == 0 else 0.0, 1, skip="").move((0, 0, 0), rot=(-sy * 24, 0, 0)).move((0, sy * 0.36, 1.72)).look("b_moss", 1.5, 2.05, ao=0.3))
    return g


def chop_block(l):
    """a chopping block and three split pieces (no axe)"""
    g = log((0, 0, -0.02), (0, 0, 0.62), 0.40, (12, 7, 5)[l], "bark", taper=0.92, ends=(0, 1), rings=l == 0, foot=0.12 if l == 0 else 0)
    for x, y, t in ((0.72, -0.18, 25), (0.55, 0.42, 70), (-0.75, 0.05, -35))[:(3, 2, 0)[l]]:
        o = [(-0.16, 0.0, -0.7, -0.5), (0.0, 0.27, 0, 1), (0.16, 0.0, 0.7, -0.5)]
        k = bar(o, -0.28, 0.28).look("wood", ao=0.3, fn=lambda p, q, h, d: ("sand", 0.8, 0.0) if abs(q.x) > 0.9 else ("wood", 0.6 + 0.2 * q.z, d))
        g.add(k.move((x, y, 0.0), rot=(0, 0, t)))
    return g


def bench(l):
    """a split log on two short ones"""
    g = Geo()
    for x in (-0.72, 0.72):
        g.add(log((x, -0.27, 0.2), (x, 0.27, 0.2), 0.21, (8, 5, 4)[l], "bark"))
    P = [(0.30, 0.56, 0.35, 1), (-0.30, 0.56, -0.35, 1), (-0.32, 0.50, -1, 0.1), (-0.20, 0.37, -0.75, -0.65), (0.20, 0.37, 0.75, -0.65), (0.32, 0.50, 1, 0.1)]
    s = bar(P if l < 2 else [P[0], P[1], P[3], P[4]], -1.15, 1.15)
    g.add(s.look("wood", ao=0.4, fn=lambda p, q, h, d: ("sand", 0.8, 0.0) if abs(q.x) > 0.9 else ("wood", 0.55 + 0.25 * q.z, d)))
    return g


def lantern(l):
    """a crooked post with a lantern that glows"""
    n = (6, 5, 4)[l]
    g = tube([(0, 0, -0.04), (0.03, 0, 0.9), (-0.02, 0, 1.75), (0.12, 0, 2.30), (0.42, 0, 2.52), (0.66, 0, 2.44)] if l == 0 else [(0, 0, -0.04), (0, 0, 1.9), (0.62, 0, 2.48)], [0.15, 0.115, 0.10, 0.095, 0.085, 0.07] if l == 0 else [0.14, 0.10, 0.07], n, dome=l < 2).look("bark", -0.2, 2.6, ao=0.3)
    g.add(place(cage(l), (0.62, 0, 2.42 if l < 2 else 2.58), s=1.15))
    if l < 2:
        g.add(place(pebble(1.0, 0.85, 0.66, l), (-0.18, -0.12, -0.02), (0, 0, 40), 0.44))
    return g


def toy_bike(l, ramp):
    """a plain bike seen from afar: 1.5 long, standing along x"""
    g = Geo()
    R, n = 0.36, (11, 7, 6)[l]
    for x in (-0.52, 0.52):
        if l < 2:
            g.add(hoop(R - 0.055, 0.062, n, (4, 3)[l], "slate", h=0.45, ao=0.0).move((x, 0, R)))
        else:
            g.add(aim(lathe([(0, -0.05), (R, 0), (0, 0.05)], n), (x, 0, R), (0, 1, 0)).look("slate", h=0.45, ao=0))
        if l == 0:
            g.add(aim(lathe([(0, -0.05), (0.085, -0.045), (0.085, 0.045), (0, 0.05)], 5), (x, 0, R), (0, 1, 0)).look("cream", h=0.7, ao=0))
    C = dict(rear=(-0.52, 0, R), bb=(-0.10, 0, 0.32), seat=(-0.24, 0, 0.80), head=(0.33, 0, 0.84), front=(0.52, 0, R))
    for a, b, r in (("rear", "bb", 0.035), ("rear", "seat", 0.03), ("bb", "seat", 0.045), ("bb", "head", 0.06), ("seat", "head", 0.05), ("head", "front", 0.045)) if l == 0 else (("rear", "bb", 0.035), ("bb", "head", 0.06), ("seat", "head", 0.05), ("head", "front", 0.045)) if l == 1 else (("rear", "head", 0.07), ("head", "front", 0.05)):
        g.add(tube([C[a], C[b]], r * (1, 1.2, 1.5)[l], (4, 3, 3)[l], dome=l == 0 and r > 0.045).look(ramp, h=0.62, ao=0.0))
    if l < 2:
        g.add(rbox(0.30, 0.15, 0.075, 0.0, 1).move((-0.27, 0, 0.775)).look("slate", h=0.4, ao=0))
        g.add(tube([(0.33, 0, 0.82), (0.30, 0, 0.98)], 0.035, 3, dome=False).look(ramp, h=0.6, ao=0)).add(tube([(0.27, -0.30, 1.0), (0.31, 0, 0.98), (0.27, 0.30, 1.0)], 0.04, (4, 3)[l]).look("slate", h=0.5, ao=0))
    return g


def bike_rack(l):
    """two bikes leaning on a rack of logs"""
    g = Geo()
    n = (7, 5, 3)[l]
    g.add(log((-1.75, 0.20, 0.80), (1.75, 0.20, 0.80), 0.12, n))
    for x in (-1.5, 1.5):
        g.add(log((x, 0.24, -0.03), (x, 0.24, 0.94), 0.14, n, "bark", ends=(0, 1)))
    for x, t, ramp in ((-0.78, 5, "blue"), (0.80, 176, "coral")):
        g.add(place(toy_bike(l, ramp), (x, -0.14, 0.0), (-11, 0, t) if t < 90 else (11, 0, t)))
    return g


# ------------------------------------------------------------------ finish: THE GIANT BIKE
FX_, FR, FZ = 5.12, 1.66, 5.66                                # where the wheels stand, their radius, the height of the frame


def wheel(l, lean=0.0, roll=0.0):
    """a tree slice as a wheel, standing on z 0: a light sawn face in a thick ring of lumpy bark, the lumps are the knobs of the tyre. lean, roll: degrees"""
    n, step = ((27, 3), (18, 3), (9, 1))[l]
    g = Geo()
    R, D = FR, 0.36
    b, rows = Geo(), []
    for q, y, ny in ((0.80, -D, -1.6), (0.97, -D - 0.07, -0.8), (1.0, D, 0.25)) if l < 2 else ((0.86, -D, -1.2), (1.0, D, 0.25)):
        row = []
        for k in range(n):                                    # valley, lump, lump
            v = l < 2 and k % step == 0
            r = R * q * ((1.0 if q < 0.9 else 0.90) if v else (1.0 if q < 0.9 else 1.075 + 0.02 * ((k * 7) % 5 - 2) / 2))
            a = math.tau * k / n + (0.0 if v or l == 2 else 0.05 * (1 if k % step == 1 else -1))
            i = b.v((r * math.cos(a), y, r * math.sin(a)), (math.cos(a), ny, math.sin(a)))
            row.append(i)
        rows.append(row)
    for a, c in zip(rows, rows[1:]):
        b.strip(a, c)
    low = R * 0.94
    g.add(b.look("bark", ao=0.2, fn=lambda p, q, h, d: ("bark", (0.20 if math.hypot(p.x, p.z) < low else 0.62) + 0.14 * p.z / R, d)))
    m = (13, 9, 7)[l]
    at = lambda q, y, m=m: [(R * q * math.cos(math.tau * k / m), y, R * q * math.sin(math.tau * k / m)) for k in range(m)]
    for a, c, h in ((0.84, 0.58, 0.84), (0.58, 0.45, 0.36), (0.45, 0.0, 0.84)) if l == 0 else ((0.86, 0.52, 0.84), (0.52, 0.0, 0.50)) if l == 1 else ((0.90, 0.0, 0.74),):      # the sawn face with its year ring
        k = Geo()
        o = [k.v(p, (0, -1, 0)) for p in at(a, -D + 0.012)]
        if c:
            k.strip(o, [k.v(p, (0, -1, 0)) for p in at(c, -D + 0.012)])
        else:
            k.fan(k.v((0, -D + 0.012, 0), (0, -1, 0)), o)
        g.add(k.look("sand", h=h, ao=0.0))
    k = Geo()                                                 # the back: the sawn face goes out to the bark
    k.fan(k.v((0, D, 0), (0, 1, 0)), [k.v(b.V[i], (0, 1, 0)) for i in rows[-1]])
    g.add(k.look("sand", h=0.78, ao=0.0))
    g.move((0, 0, 0), rot=(0, roll, 0))
    if l < 2:
        g.add(aim(lathe([(0, 0), (0.26, 0.07), (0.26, 1.53), (0, 1.60)], (7, 4)[l]), (0, 0.80, 0), (0, -1, 0)).look("coral", h=0.76, ao=0))
    return place(g, (0, 0, FR + 0.10), (lean, 0, 0))


def finish_gate(l):
    """FINISH: one huge wooden bike stands over the trail; tree slices are its wheels, the plate hangs under its frame. The front wheel leans a little"""
    g = Geo()
    g.add(wheel(l).move((-FX_, 0, 0))).add(wheel(l, 3.0, 13.0).move((FX_, 0, 0)))
    H = FR + 0.10
    A, B = -4.10, 4.30                                        # where the stays and the fork meet the frame
    k = (6, 4, 3)[l]
    for y in ((-0.60, 0.60) if l < 2 else (0,)):              # the stays at the back wheel, the fork at the front wheel
        for x0, x1 in ((-FX_, A), (FX_, B)):
            m = (x0 * 0.75 + x1 * 0.25 + (0.12 if x0 < 0 else -0.12), y, H + (FZ - H) * 0.42)
            g.add(tube([(x0, y, H), m, (x1, y * 0.18, FZ)] if l == 0 else [(x0, y, H), (x1, y * 0.18, FZ)], [0.18, 0.22, 0.26] if l == 0 else [0.20, 0.25], k, dome=False).look("wood", 0.9, 7.0, ao=0.3))
    g.add(log((A - 0.35, 0, FZ), (B + 0.35, 0, FZ), 0.36, (8, 6, 4)[l]))
    g.add(log((A + 0.02, 0, FZ), (A + 0.32, 0, FZ + 1.20), 0.24, (6, 4, 3)[l], ends=(0, 0), z=(4, 8))).add(log((B + 0.02, 0, FZ), (B - 0.48, 0, FZ + 1.26), 0.26, (6, 4, 3)[l], ends=(0, 0), z=(4, 8)))
    s = Geo()                                                 # the saddle: a long soft drop
    P, F = geodesic((2, 1, 1)[l])
    for p in P:
        w = 1 + 0.55 * (-p.x)
        s.v((A + 0.38 + p.x * 1.02, p.y * 0.44 * max(0.35, w), FZ + 1.32 + p.z * 0.27 * (0.85 + 0.15 * w)), (p.x, p.y * 1.6, p.z * 2.2))
    for t in F:
        s.tri(*t)
    g.add(s.look("coral", FZ + 0.84, FZ + 1.74, ao=0.2))
    for sy in ((-1, 1) if l < 2 else (-1,)):                  # the handlebar with coral grips
        c = [(B - 0.44, 0, FZ + 1.16), (B - 0.70, sy * 0.62, FZ + 1.56), (B - 1.35, sy * 1.02, FZ + 1.50)]
        g.add(tube(c if l == 0 else [c[0], c[2]], 0.15, (5, 3, 3)[l], dome=False).look("bark", FZ - 0.2, FZ + 1.8, ao=0.0))
        if l < 2:
            d = (V3(c[2]) - V3(c[1])).normalized()
            g.add(tube([V3(c[2]) - d * 0.10, V3(c[2]) + d * 0.62], 0.215, (6, 4)[l]).look("coral", h=0.72, ao=0.0))
    for x in ((-1.7, 1.7) if l == 0 else ()):                  # what the plate hangs on
        g.add(tube([(x, -0.44, FZ - 0.21), (x, -0.36, FZ + 0.28), (x, 0.05, FZ + 0.26)], 0.085, 4, dome=False).look("coral", h=0.62, ao=0))
    return g


def finish_plate(l):
    """FinishPlate: a flat cream board in a wooden frame, for the word"""
    g = board(4.90, 1.36, 0.26, 0.22, "bark", FZ - 1.44, -0.62, val=0.62)
    return g.add(board(4.52, 0.98, 0.14, 0.04, "cream", FZ - 1.25, -0.66, val=0.80, back=False))


# ------------------------------------------------------------------ the big ramp: BIRD HOUSE STREET
RL, RH = 16.0, 5.2


def rh(y):
    return RH * (max(0.0, min(RL, y)) / RL) ** 1.8


def bird_house(l, ramp, roof):
    """nobody at home: a round hole in a small painted house"""
    g = Geo()
    if l < 2:
        o = round_outline([(-0.60, 0), (0.60, 0), (0.66, 1.02), (0, 1.70), (-0.66, 1.02)], [0.12, 0.12, 0.0, 0.0, 0.0] if l == 0 else 0.0, 1)
        g.add(extrude(o, 1.15, 0.05 if l == 0 else 0.0, back=True, tilt=0.12).move((0, -0.575, 0)).look(ramp, -0.1, 1.8, ao=0.35))
    else:
        g.add(rbox(1.25, 1.1, 1.2, 0, skip="t").look(ramp, h=0.6, ao=0))
    q = [(-1.02, 0.80), (0.0, 1.72), (1.02, 0.80), (1.02, 1.04), (0.0, 1.98), (-1.02, 1.04)]
    if l < 2:
        o = [(-1.03, 0.78, -0.3, -1), (0.0, 1.70, 0, -1), (1.03, 0.78, 0.3, -1), (1.13, 0.92, 1, 0.1), (0.0, 1.96, 0, 1), (-1.13, 0.92, -1, 0.1)]
        o = [(u, v, *(V3((a, b, 0)).normalized()[:2])) for u, v, a, b in o]
        g.add(extrude(o, 1.62, 0.0, back=True, tilt=0.1).move((0, -0.90, 0)).look(roof, 0.6, 2.05, ao=0.2))
    else:
        g.add(extrude([(-1.12, 0.92, -0.7, -0.7), (1.12, 0.92, 0.7, -0.7), (0.0, 1.95, 0, 1)], 1.6, 0.0, back=True).move((0, -0.88, 0)).look(roof, h=0.7, ao=0))
    n = (9, 6)[l] if l < 2 else 0
    if n:
        c = [(math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n)]
        r = Geo()                                             # the frame round the hole
        a, b, d = ([r.v((q_ * x, y, 0.80 + q_ * z), (x * nn, -1, z * nn)) for x, z in c] for q_, y, nn in ((0.45, -0.57, 1.2), (0.41, -0.645, 0.3), (0.29, -0.645, -0.3)))
        r.strip(a, b), r.strip(b, d)
        g.add(r.look("cream", h=0.85, ao=0))
        h = Geo()
        h.fan(h.v((0, -0.641, 0.80), (0, -1, 0)), [h.v((0.292 * x, -0.641, 0.80 + 0.292 * z), (0, -1, 0)) for x, z in c])
        g.add(h.look("b_hole", h=0.4, ao=0))
    if l == 0:
        g.add(tube([(0, -0.55, 0.25), (0, -0.94, 0.25)], 0.055, 4).look("bark", h=0.65, ao=0))
    return g


HOUSES = ((8.4, 2.95, "cream", "leaf"), (12.0, 4.55, "blue", "cream"), (15.3, 6.25, "coral", "cream"))      # four calm colours: coral, royal blue, leaf green, cream
HX = 5.62


def big_ramp(l):
    """16 m long, 5.2 m high, 6 m wide to ride; the planks lie exactly on the course's profile. Bright bird houses climb up beside him"""
    g = Geo()
    cuts = [[k for k in range(16)] + [15.65], [2 * k for k in range(8)] + [15.65], [0, 3, 6, 9, 12, 15.65]][l]
    X = 3.12
    for i, (y0, y1) in enumerate(zip(cuts, cuts[1:] + [RL])):
        p = Geo()
        t = math.atan2(rh(y1) - rh(y0), y1 - y0)
        up, fw = V3((0, -math.sin(t), math.cos(t))), V3((0, math.cos(t), math.sin(t)))
        e = 0.05 if l == 0 else 0.0
        P = [(V3((0, y0 + 0.012, rh(y0) - 0.07)), -fw + up * 0.3), (V3((0, y0 + e, rh(y0 + e))), up - fw * 0.30), (V3((0, y1 - e, rh(y1 - e))), up + fw * 0.30), (V3((0, y1 - 0.012, rh(y1) - 0.07)), fw + up * 0.3)] if l == 0 else [(V3((0, y0, rh(y0))), up), (V3((0, y1, rh(y1))), up)]
        if y1 == RL and l == 0:
            P = P[:3]
            P[2] = (V3((0, RL, RH)), up + fw * 0.2)
        a, b = ([p.v(q + V3((s * X, 0, 0)), nn) for q, nn in P] for s in (-1, 1))
        p.strip(a, b, closed=False)
        g.add(p.look("coral" if y1 == RL else "wood", h=0.80 if y1 == RL else (0.60, 0.80)[i % 2], ao=0.0))
        if l == 0 and i:                                      # the dark at the bottom of the gap
            d = Geo()
            a, b = ([d.v((s * X, y0 + o, rh(y0) - 0.07), (0, 0, 1)) for o in (-0.013, 0.013)] for s in (-1, 1))
            d.strip(a, b, closed=False)
            g.add(d.look("wood", h=0.0, ao=0.0))
    u = Geo()                                                 # the underside
    R = [[u.v((s * X, y, max(-0.02, rh(y) - 0.16)), (0, 0.2, -1)) for s in (-1, 1)] for y in ((1.6, 4, 7, 10, 13, 16) if l < 2 else (1.6, 3, 6, 9, 12, 16))]
    for a, b in zip(R, R[1:]):
        u.quad(a[0], a[1], b[1], b[0])
    g.add(u.look("wood", h=0.05, ao=0.0))
    for y0 in (4.6, 7.8, 11.0) if l < 2 else ():              # painted arrows: up
        for sx in (-1, 1):
            a, k = Geo(), (4, 2)[l]
            rows = [[a.v((sx * 1.75 * q / k, y, rh(y) + 0.028), (0, -0.25, 1)) for y in (y0 + 1.5 * (1 - q / k), y0 + 1.5 * (1 - q / k) + 0.74)] for q in range(k + 1)]
            for p, q in zip(rows, rows[1:]):
                a.quad(p[0], p[1], q[1], q[0])
            g.add(a.look("cream", h=0.95, ao=0.0))
    ys = ((-0.25, 2.2, 4.6, 6.9, 9.1, 11.2, 13.2, 14.8, 16.1), (-0.25, 4, 8, 12, 16.1), (-0.25, 5.5, 11, 16.1))[l]
    n = (7, 5, 3)[l]
    for sx in (-1, 1):                                        # birch rails
        c = [(sx * 3.34, y, rh(y) + 0.02) for y in ys]
        r = tube(c, 0.30, n).look("white", ao=0.3, fn=lambda p, q, h, d: ("sand", 0.8, 0.0) if abs(q.y) > 0.8 else ("white", 0.52 + 0.34 * q.z, d))
        g.add(r)
        for k in range((11, 5, 0)[l]):                        # the dark marks of a birch
            u = (k + 0.5) / (11, 5)[l] * (len(ys) - 1)       # each lies flat on one facet of the rail, on the side he sees
            i, u = int(u), u - int(u)
            see = sorted(range(n), key=lambda j: -(r.N[i * n + j] + r.N[i * n + (j + 1) % n]).dot(V3((-sx * 0.55, -0.1, 1))))[:3]
            j = see[(k * 2) % 3]
            a, b, c2, d2 = (r.V[q] for q in (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
            m = (b - a).cross(d2 - a).normalized()
            m = m if m.dot(r.N[i * n + j]) > 0 else -m
            o, s, w = (a.lerp(b, 0.5)).lerp(d2.lerp(c2, 0.5), u) + m * 0.005, (b - a) * 0.46, (d2 - a).normalized() * 0.10
            f = Geo()
            f.quad(*(f.v(o + d, m) for d in (s, w, -s, -w)))
            g.add(f.look("slate", h=0.35, ao=0.0))
    g.add(tube([(-3.3, RL + 0.02, RH - 0.145), (3.3, RL + 0.02, RH - 0.145)], 0.145, (8, 5, 3)[l]).look("coral", RH - 0.35, RH + 0.05, ao=0.0))    # the lip
    for y, z, _, _ in HOUSES:
        for sx in (-1, 1):
            if l < 2:
                g.add(log((sx * 3.34, y, -0.03), (sx * 3.34, y, rh(y) - 0.15), 0.27, (7, 5)[l], "bark", ends=(0, 0), ao=0.3))
            g.add(log((sx * HX, y, -0.03), (sx * HX, y, z + 0.05), 0.24, (7, 5, 3)[l], "bark", ends=(0, 0), ao=0.3))
        if l < 2:
            g.add(log((-HX - 0.45, y, rh(y) - 0.72), (HX + 0.45, y, rh(y) - 0.72), 0.20, (6, 4)[l], ao=0.0))
    for sx in (-1, 1):
        for i, (y, z, _, _) in enumerate(HOUSES):
            ramp, roof = HOUSES[i if sx < 0 else (i + 1) % 3][2:]
            g.add(place(bird_house(l, ramp, roof), (sx * HX, y, z), (0, 0, -sx * 12), 0.90))
    return g.move((0, -RL / 2, 0))


# ------------------------------------------------------------------ all of it
AIR = ("Ring", "start_rock")                                # these do not stand on a flat ground at z 0
PIECES = {"Ring_big_1": ring_big, "Ring_big_2": lambda l: ring_big(l, 30), "podium": podium, "bunting": bunting, "log_stand": log_stand, "log_stand_fans_a": lambda l: fans(l, 0), "log_stand_fans_b": lambda l: fans(l, 1),
          "start_gate": start_gate, "firewood": firewood, "chop_block": chop_block, "bench": bench, "lantern": lantern, "bike_rack": bike_rack, "finish_gate": finish_gate, "big_ramp": big_ramp,
          "start_rock": lambda l: start_rock.build(l, T)}
PLATES = {"StartPlate": (start_plate, "start_gate", dict(centre=[0, 4.47, 0.385], w=4.6, h=0.62)), "FinishPlate": (finish_plate, "finish_gate", dict(centre=[0, 4.90, 0.662], w=4.4, h=0.88))}
FAR = {"Ring_big_1": (24, 58), "Ring_big_2": (24, 58), "podium": (24, 58), "log_stand": (24, 58), "start_gate": (24, 58), "finish_gate": (30, 70), "big_ramp": (30, 70), "start_rock": (45, 90)}    # metres from the camera where LOD1 and LOD2 begin (Coder 2: 24 and 58)
SHADOW = {"podium": dict(r=1.0, h=1.0, rx=3.0, rz=1.0), "bunting": dict(r=0.25, h=3.0, rx=3.0, rz=0.2), "log_stand": dict(r=1.4, h=1.8, rx=5.3, rz=1.7), "start_gate": dict(r=0.6, h=5.0, rx=4.4, rz=0.5),
          "firewood": dict(r=0.6, h=1.8, rx=1.5, rz=0.6), "chop_block": dict(r=0.5, h=0.6), "bench": dict(r=0.4, h=0.55, rx=1.15, rz=0.35), "lantern": dict(r=0.35, h=2.4), "bike_rack": dict(r=0.5, h=1.0, rx=1.75, rz=0.45),
          "finish_gate": dict(r=1.2, h=6.4, rx=6.8, rz=0.6), "big_ramp": dict(r=2.0, h=5.0, rx=3.6, rz=8.0)}


def main():
    out = arg('out')
    os.makedirs(out, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    col = bpy.context.scene.collection
    only = [k for k in arg('only', '').split(',') if k]
    objs, info, bad = [], {}, 0

    def make(g, name, **k):
        g.mat = [WALL if m == "M_Toy" else m for m in g.mat]
        ob = T.to_object(g, name, col, k, stands=not name.startswith(AIR))
        objs.append(ob)
        return ob
    for name, fn in PIECES.items():
        if only and name not in only:
            continue
        t, d = [], None
        for l in range(3):
            ob = make(fn(l), name + ("", "_LOD1", "_LOD2")[l], reach=0.7, ground=not name.startswith(AIR))
            t.append(T.tris(ob))
            if d is None:
                P = [v.co for v in ob.data.vertices]
                d = [[round(min(p[k] for p in P), 2), round(max(p[k] for p in P), 2)] for k in range(3)]
        over = any(a > b for a, b in zip(t, LIMIT[name]))
        bad += over
        info[name] = dict(tris=t, limit=LIMIT[name], size=dict(x=d[0], y=d[2], z=[-d[1][1], -d[1][0]]), shadow=SHADOW.get(name), lod_from=FAR.get(name, (18, 40)), materials=sorted({m.name for m in objs[-3].data.materials}))
        print("SETS", name, t, "limit", LIMIT[name], "OVER" if over else "ok", d)
    for name, (fn, of, at) in PLATES.items():
        if of in info:
            ob = make(fn(0), name, reach=0.4, ground=False)
            info[name] = dict(tris=[T.tris(ob)], goes_with=of, plate=at)
            print("SETS", name, T.tris(ob))
    T.export(objs, os.path.join(out, "sets-kit-full.glb"))
    with open(os.path.join(out, "kit.json"), "w") as f:
        json.dump(info, f, indent=1)
    print("SETS done", len(objs), "nodes,", bad, "over the limit")


if __name__ == "__main__":
    main()
