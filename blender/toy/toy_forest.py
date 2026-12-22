"""Toy Trail, the forest kit (Blender C): trees, plants, stone, wood, the forester's hut, the sample trail.

  blender -b --factory-startup -P toy_forest.py -- <out_dir>
-> <out_dir>/forest-kit-full.glb  every piece with _LOD1 and _LOD2 (own nodes, origin at the bottom centre)
   <out_dir>/kit.json              triangles, sizes and the soft shadow of each piece
   <out_dir>/ground-sample.glb, layout-sample.json   the curved trail and the places for the preview picture (not for the game)
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toy_lib import (V3, Geo, balls, export, extrude, lathe, mix, rbox, round_outline, rpoly, sstep, to_object, tris,
                     tube)

LIMIT = {                                                     # triangles close / medium / far (the guide's tables)
    "forest_tree_round_01": (600, 300, 120), "forest_pine_01": (350, 180, 80), "forest_birch_01": (600, 300, 120), "forest_bush_01": (220, 110, 50),
    "forest_fern_01": (120, 60, 24), "forest_flowers_01": (240, 120, 48), "forest_mushrooms_01": (180, 90, 40), "forest_tuft_01": (30, 15, 6),
    "forest_stump_01": (400, 200, 80), "forest_rock_01": (400, 200, 80), "forest_fence_01": (400, 200, 80), "forest_hut_01": (1800, 800, 200),
    "forest_ramp_01": (1500, 700, 250), "forest_trail_12m": (2700, 1350, 360)}    # (12 x 12 m = nine ground modules)


# ------------------------------------------------------------------ plants
def puffs(ramp, S, own=0.55):
    """each soft ball keeps a little of its own light top and dark foot, so the crown reads as balls, not as one lump"""
    def f(p, n, h, d):
        w = [math.exp(-((p - V3(s[:3])).length - s[3]) / 0.13) for s in S]                     # (soft between two balls: a hard change zigzags on the light versions)
        q = sum(k * (p.z - s[2]) / s[3] for k, s in zip(w, S)) / sum(w)
        return ramp, h * (1 - own) + own * (q * 0.46 + 0.52), d
    return f


def tree(l):
    g = Geo()
    S = [(-0.46, -0.16, 2.16, 1.06), (0.70, -0.04, 2.50, 0.88), (-0.02, 0.16, 3.32, 0.86)]
    crown = balls(S, (3.5, 2.5, 2)[l], k=0.20, centre=(0.06, 0.0, 2.58), one=0.42)
    crown.look("leaf", 1.1, 4.2, ao=0.95, fn=puffs("leaf", S))
    trunk = lathe([(0.40, 0.0), (0.27, 0.20), (0.205, 0.62), (0.19, 1.45)] if l == 0 else [(0.38, 0.0), (0.22, 0.35), (0.19, 1.45)]
                  if l == 1 else [(0.33, 0.0), (0.19, 1.5)], (10, 7, 5)[l] if l else 9)
    trunk.look("bark", 0.0, 1.9, ao=0.9)
    g.add(trunk).add(crown)
    return g.lean(3.5, 'x')


def bush(l):
    S = [(-0.25, -0.02, 0.42, 0.50), (0.42, -0.06, 0.30, 0.36)]
    b = balls(S, (4, 2.5, 2)[l], k=0.08, centre=(0.06, 0.0, (0.05, -0.01, 0.05)[l]), one=0.35, floor=0.05).move((0, 0, -0.05))
    if l:
        b.cull(lambda c, n: c.z > (0, 0.004, 0.02)[l])
    return b.look("leaf2", 0.0, 0.88, ao=0.9, fn=puffs("leaf2", S, 0.4))


def tuft(l):
    """five thick leaves, bent outward; each is one outline seen from both sides, its normals round it"""
    g = Geo()
    L = [(0.00, 0.02, 0.36, 0.085, 0, 0.03), (0.105, 0.0, 0.29, 0.078, 24, 0.09), (-0.105, 0.01, 0.31, 0.080, -21, 0.08),
         (0.05, -0.07, 0.20, 0.072, 58, 0.07), (-0.06, -0.06, 0.19, 0.070, -64, 0.07)][:(5, 3, 2)[l]]
    for x, y, h, w, lx, out in L:
        for face in ((-1, 1) if l < 2 else (-1,)):
            b = Geo()
            up = lambda sx: (sx * 0.42, face * 0.16, 1.0)     # (lit like the ground they grow from)
            p = [b.v((-w * 0.7, 0, 0), up(-1)), b.v((w * 0.7, 0, 0), up(1)), b.v((w, -out * 0.25, h * 0.55), up(1)),
                 b.v((0, -out, h), (0, face * 0.1, 1)), b.v((-w, -out * 0.25, h * 0.55), up(-1))]
            for t in ((0, 1, 2), (0, 2, 4), (4, 2, 3)) if l == 0 else ((0, 1, 3),):
                a, q, r = (b.V[p[i]] for i in t)
                s = (q - a).cross(r - a).y * face > 0
                b.F.append(tuple(p[i] for i in (t if s else (t[0], t[2], t[1]))))
                b.mat.append("M_Toy")
            b.look("lime", fn=lambda p, n, h_, d: ("lime", 0.30 + 0.75 * min(1, p.z / 0.3), 0.40 * (1 - sstep(0.0, 0.13, p.z))))
            g.add(b.move((x, y, 0), (0, lx * 0.8, lx)))
    return g


def flower(l, ramp, h, lean, turn, size=1.0):
    """five round petals as one shape, a button, a thick stem and two leaves"""
    g = Geo()
    r = 0.185 * size
    head = Geo()
    c, u = head.v((0, 0, 0.004), (0, 0, 1)), head.v((0, 0, -0.045), (0, 0, -1))
    if l == 0:
        P = [(math.radians(72 * k + a), q) for k in range(5) for a, q in ((0, 0.52), (11, 0.88), (24, 1.03), (36, 1.07), (48, 1.03), (61, 0.88))]
        U = P[0::3]                                           # (seen from behind: notches and tips only)
    else:
        P = U = [(math.radians(36 * k), (0.66, 1.05)[k % 2]) for k in range(10)] if l == 1 else [(math.radians(72 * k), 1.0) for k in range(5)]

    def rim(L, up):
        o = []
        for a, q in L:
            d = V3((math.cos(a), math.sin(a), 0))
            o.append(head.v(d * q * r + V3((0, 0, 0.030 if q > 0.9 else 0.012)), d * 0.55 + V3((0, 0, 1)) if up else d * 0.9 - V3((0, 0, 0.7))))
        return o
    head.fan(c, rim(P, True))
    if l < 2:
        head.fan(u, rim(U, False))
    head.look(ramp, ao=0.0, fn=lambda p, n, h_, d: (ramp, 0.42 + 0.55 * min(1, math.hypot(p.x, p.y) / r) if n.z > 0 else 0.42,
                                            0.30 * (1 - min(1, math.hypot(p.x, p.y) / (r * 0.6))) if n.z > 0 else 0.0))
    if l < 2:
        b = Geo()
        b.fan(b.v((0, 0, 0.082), (0, 0, 1)), [b.v((r * 0.42 * math.cos(k * math.tau / 7), r * 0.42 * math.sin(k * math.tau / 7), 0.010),
                                                  (math.cos(k * math.tau / 7), math.sin(k * math.tau / 7), 0.5)) for k in range(7 if l == 0 else 5)] if l == 0 else
              [b.v((r * 0.42 * math.cos(k * math.tau / 4), r * 0.42 * math.sin(k * math.tau / 4), 0.010), (math.cos(k * math.tau / 4), math.sin(k * math.tau / 4), 0.5)) for k in range(4)])
        head.add(b.look("sand", h=0.85, ao=0.0))
    head.move((0, 0, h), (32, 0, 0))
    g.add(head)
    g.add(tube([(0, 0, 0), (0, 0.004, h + (0.02 if l == 2 else -0.012))], 0.030 * size, 3, dome=False).look("leaf2", 0.0, h, ao=0.6))
    if l < 2:
        if l == 0:
            for s in (-1, 1):
                f = Geo()
                a = f.v((0, -0.01, h * 0.08), (0, -0.6, 1))
                b = f.v((s * 0.10, -0.062, h * 0.30), (0, -0.6, 1))
                c = f.v((s * 0.10, 0.062, h * 0.30), (0, 0.6, 1))
                e = f.v((s * 0.20, 0.0, h * 0.36), (s * 0.3, 0, 1))
                f.quad(a, b, e, c)
                g.add(f.look("leaf2", 0.0, h * 0.5, ao=0.3))
    return g.move((0, 0, 0), (0, lean, turn))


def mushroom(l, size, turn, lean):
    g = Geo()
    n = (13 if size > 1 else 11, 8, 6)[l]
    stem = lathe([(0.115, 0.0), (0.082, 0.27)] if l < 2 else [(0.11, 0.0), (0.06, 0.46)], (8, 5, 3)[l])
    prof = [(0.075, 0.235), (0.215, 0.215), (0.250, 0.262), (0.205, 0.375), (0.110, 0.445), (0.0, 0.468)] if l == 0 else \
        [(0.07, 0.235), (0.245, 0.240), (0.185, 0.395), (0.0, 0.468)] if l == 1 else [(0.24, 0.225), (0.17, 0.40), (0.0, 0.468)]
    cap = lathe(prof, n)
    dots = Geo()
    if l == 0:                                                # the dots: low pads that follow the cap's own surface
        skin = BVHTree.FromPolygons([tuple(p) for p in cap.V], cap.F)
        for a, e, r in ((-1.75, 0.60, 0.060), (-0.70, 0.42, 0.046), (0.75, 0.62, 0.054), (2.4, 0.60, 0.056), (-1.1, 1.24, 0.048))[:5 if size > 1 else 4]:
            d = V3((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            m = V3((0, 0, 0.25))
            u = d.orthogonal().normalized()
            w = d.cross(u)
            ring = []
            for k in range(6):
                q = (d * 0.24 + (u * math.cos(k * math.tau / 6) + w * math.sin(k * math.tau / 6)) * r).normalized()
                hit = skin.ray_cast(m, q)
                ring.append((hit[0] + q * 0.005, q))
            mid = skin.ray_cast(m, d)[0] + d * 0.022
            dots.fan(dots.v(mid, d), [dots.v(p, q + d) for p, q in ring])
    g.add(stem.look("cream", 0.0, 0.40, ao=0.8)).add(cap.look("coral", 0.17, 0.46, ao=0.6)).add(dots.look("cream", h=0.8, ao=0.0))
    return g.move((0, 0, 0), (0, lean, turn), size)


def flowers(l):
    g = Geo()
    for i, (x, y, h, r, le, tu, s) in enumerate(((0.10, 0.12, 0.56, "coral", 4, 10, 1.05), (0.38, -0.04, 0.42, "cream", 9, -14, 0.95),
                                                 (-0.26, 0.02, 0.44, "cream", -8, 22, 1.0), (-0.02, -0.24, 0.30, "coral", -5, 6, 0.80))):
        g.add(flower(l, r, h, le, tu, s).move((x, y, 0)))
    return g


def mushrooms(l):
    """three small brown forest mushrooms"""
    g = Geo()
    for x, y, s, tu, le in ((0.0, 0.02, 0.62, 20, 5), (0.20, -0.07, 0.42, 130, 10), (-0.17, -0.09, 0.34, 70, -12)):
        n = (9, 7, 5)[l]
        m = lathe([(0.115, 0.0), (0.085, (0.27, 0.432, 0.372)[l])], (5, 4, 3)[l]).look("cream", 0.0, 0.40, ao=0.8)
        prof = [(0.080, 0.255), (0.250, 0.250), (0.172, 0.400), (0.0, 0.455)] if l == 0 else \
            [(0.235, 0.235), (0.17, 0.40), (0.0, 0.455)] if l == 1 else [(0.24, 0.235), (0.0, 0.45)]
        g.add(m).add(lathe(prof, n).look("cap", 0.17, 0.46, ao=0.5).move((x * 0, 0, 0)))
        for q in range(len(g.V) - len(m.V) - n * (len(prof) - 1) - 1, len(g.V)):
            p = g.V[q]
            a, k = math.radians(tu), math.tan(math.radians(le))
            px, py = (p.x + k * p.z) * s, p.y * s
            g.V[q] = V3((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a), p.z * s))
            nn = g.N[q]
            g.N[q] = V3((nn.x * math.cos(a) - nn.y * math.sin(a), nn.x * math.sin(a) + nn.y * math.cos(a), nn.z))
    return g


def pine(l):
    """three stacked rounded cones on a short trunk"""
    g = Geo()
    n = (14, 8, 7)[l]
    for i, (z, r, h, tx, x) in enumerate(((1.10, 1.52, 2.60, 2.0, 0.0), (2.62, 1.22, 2.25, -2.5, 0.05), (4.05, 0.90, 2.05, 1.5, 0.0))):
        top = i == 2
        if l == 0:
            p = [(0.0, z + 0.20), (r * 0.90, z), (r, z + 0.20), (r * 0.66, z + h * 0.46)]   # (a thick round hem)
            p += [(r * 0.24, z + h * 0.88), (0.0, z + h * 0.99)] if top else [(r * 0.30, z + h * 0.76)]
        elif l == 1:
            p = [(r * 0.30, z + 0.24), (r, z + 0.08)] + ([(r * 0.56, z + h * 0.48), (r * 0.16, z + h * 0.92), (0.0, z + h * 0.98)] if top else
                                                         [(r * 0.58, z + h * 0.46), (r * 0.30, z + h * 0.76)])
        else:
            p = [(0.0, z + 0.20), (r, z + 0.08)] + ([(0.0, z + h * 0.98)] if top else [(r * 0.30, z + h * 0.76)])
        c = lathe(p, n, phase=i * math.pi / n)
        c.look("pine", ao=0.85, fn=lambda q, nn, hh, d, z=z, h=h, i=i: ("pine", 0.16 + 0.10 * i + 0.95 * min(1, max(0, (q.z - z) / (h * 0.85))) if nn.z > -0.2 else 0.0, d))
        g.add(c.move((x, 0, 0), (tx, -tx * 0.6, 0)))
    t = lathe([(0.36, 0.0), (0.23, 0.22), (0.19, 1.5)] if l < 2 else [(0.30, 0.0), (0.18, 1.4)], (7, 5, 3)[l])
    g.add(t.look("bark", 0.0, 1.9, ao=0.9))
    return g.lean(1.5, 'x')


def birch(l):
    """a slim white trunk with a few dark marks and a light, airy crown"""
    g = Geo()
    n = (8, 6, 3)[l]
    prof = [(0.27, 0.0), (0.175, 0.24), (0.15, 1.3), (0.134, 2.255), (0.115, 3.6)] if l == 0 else [(0.25, 0.0), (0.16, 0.35), (0.138, 2.15), (0.12, 3.6)] if l == 1 else [(0.21, 0.0), (0.12, 3.6)]
    t = lathe(prof, n)
    rad = lambda z: next(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(prof, prof[1:]) if z <= b[1])
    t.look("white", 0.0, 3.0, ao=0.9)
    if l < 2:                                                 # the marks: each lies flat on the two sides next to a corner of the trunk
        for k, z, w in [((3 * i) % 8, 0.45 + 0.19 * i, (1.0, 0.75, 0.9)[i % 3]) for i in range(0, 13, 1 if l == 0 else 2)]:
            a = math.tau * (k % n) / n
            m = Geo()
            c = math.cos(math.pi / n)
            pt = lambda da, dz: V3((math.cos(a + da), math.sin(a + da), 0)) * ((rad(z + dz) * (c / math.cos(abs(da) - math.pi / n)) if da else rad(z + dz)) + 0.0045) + V3((0, 0, z + dz))
            e = math.tau / n * 0.98 * w
            nn = lambda da: (math.cos(a + da), math.sin(a + da), 0)
            q = [m.v(pt(-e, 0.012), nn(-e)), m.v(pt(0, 0.046 * w), nn(0)), m.v(pt(e, -0.012), nn(e)), m.v(pt(0, -0.046 * w), nn(0))]   # (a flat dash, not a diamond)
            m.tri(q[0], q[1], q[3]), m.tri(q[1], q[2], q[3])
            t.add(m.look("slate", h=0.35, ao=0.0))
    g.add(t)
    S = [(-0.42, -0.10, 3.70, 0.80), (0.50, 0.02, 4.05, 0.74), (-0.10, 0.12, 4.75, 0.82), (0.16, -0.04, 5.55, 0.60)]
    crown = balls(S, (4, 3, 2)[l], k=0.16, centre=(0.04, 0.0, 4.35), one=0.40)
    g.add(crown.look("young", 2.8, 6.1, ao=0.9, fn=puffs("young", S)))
    wave = lambda z: 0.16 * math.sin(z * 0.75)

    def bend(z):                                              # (the trunk bends at its rings only, so the marks have to follow those straight pieces)
        for a, b in zip(prof, prof[1:]):
            if z <= b[1]:
                return wave(a[1]) + (wave(b[1]) - wave(a[1])) * (z - a[1]) / (b[1] - a[1])
        return wave(z)
    return g.deform(lambda p: (p.x + bend(p.z), p.y, p.z))


def fern(l):
    """six arching fronds, each one broad leaf with a scalloped edge and a fold along its middle"""
    g = Geo()
    K = (6, 5, 4)[l]
    for i in range(K):
        a = math.tau * i / K + 0.3 * (i % 2)
        s = 1.0 + 0.16 * ((i * 7) % 3 - 1)
        L = ([(0.02, 0.05, 0.035), (0.17, 0.33, 0.115), (0.27, 0.43, 0.080), (0.40, 0.47, 0.115), (0.62, 0.30, 0.0)] if l == 0 else
             [(0.02, 0.05, 0.04), (0.25, 0.42, 0.12), (0.62, 0.30, 0.0)])
        for up in ((1, -1) if l == 0 else (1,)):
            M = L if up > 0 else [L[0], L[2], L[4]]
            f = Geo()
            rows = []
            for j, (r, z, w) in enumerate(M):
                b, c = M[max(0, j - 1)], M[min(len(M) - 1, j + 1)]
                t = V3((c[0] - b[0], 0, c[1] - b[1])).normalized()
                nn = V3((-t.z, 0, t.x)) * up
                nn = nn * 0.6 + V3((0, 0, 0.6 * up))
                if w == 0:
                    rows.append([f.v((r * s, 0, z * s), nn)])
                else:
                    rows.append([f.v((r * s, -w * s, z * s - 0.02), nn + V3((0, -0.35 * up, 0))), f.v((r * s, 0, z * s + 0.02), nn), f.v((r * s, w * s, z * s - 0.02), nn + V3((0, 0.35 * up, 0)))])
            for A, B in zip(rows, rows[1:]):
                if len(B) == 1:
                    f.tri(A[0], A[1], B[0]), f.tri(A[1], A[2], B[0])
                else:
                    f.quad(A[0], A[1], B[1], B[0]), f.quad(A[1], A[2], B[2], B[1])
            f.look("leaf2", ao=0.4, fn=lambda p, n, h, d, up=up: ("leaf2", 0.30 + 1.2 * p.z if up > 0 else 0.10, d * 0.8 + 0.25 * (1 - sstep(0.0, 0.25, p.z))))
            g.add(f.move((0, 0, 0), (0, 0, math.degrees(a))))
    return g


def stump(l):
    """a sawn stump with thick roots and one small shoot"""
    g = Geo()
    n = (20, 8, 6)[l]
    b = lathe([(0.60, 0.0), (0.50, 0.11), (0.41, 0.26), (0.385, 0.46), (0.33, 0.525)] if l == 0 else [(0.58, 0.0), (0.40, 0.17), (0.34, 0.52)] if l == 1 else [(0.52, 0.0), (0.34, 0.52)], n)
    if l < 2:
        b.deform(lambda p: (lambda w: (p.x * w, p.y * w, p.z))(1 + (0.19 if n == 20 else 0.12) * (1 - sstep(0.0, 0.36, p.z)) * math.cos((5 if n == 20 else 4) * math.atan2(p.y, p.x))))
    g.add(b.look("bark", -0.1, 0.62, ao=0.8))
    r1 = 0.33 if l == 0 else 0.34
    cut = lathe([(r1, 0.526 if l == 0 else 0.521), (r1 * 0.62, 0.534), (0.0, 0.538)] if l == 0 else [(r1, 0.521), (0.0, 0.53)], n)
    g.add(cut.look("sand", ao=0.0, fn=lambda p, nn, h, d: ("sand", 0.95 if math.hypot(p.x, p.y) > 0.25 else 0.50 if math.hypot(p.x, p.y) > 0.1 else 0.9, 0.0)))
    if l == 0:
        for s, z in ((-1, 0.18), (1, 0.13)):
            f = Geo()
            a, e = f.v((0, 0, 0), (0, -0.3, 1)), f.v((s * 0.15, 0, z), (s * 0.2, -0.2, 1))
            u, v = f.v((s * 0.10, -0.045, z * 0.75), (0, -0.4, 1)), f.v((s * 0.05, 0.045, z * 0.85), (0, 0.2, 1))
            f.quad(a, u, e, v)
            g.add(f.look("young", h=0.75, ao=0.0).move((0.44, -0.22, 0.10), (0, 0, 20)))
    return g


# ------------------------------------------------------------------ stone, wood
def stone(sx, sy, sz, cuts, r, seg):
    """a rounded cube with two or three big planes cut off"""
    pl = [((1, 0, 0.16), sx / 2), ((-1, 0, 0.22), sx / 2), ((0, 1, 0.18), sy / 2), ((0, -1, 0.20), sy / 2), ((0.08, -0.06, 1), sz),
          ((0, 0, -1), 0.04)] + cuts
    return rpoly(pl, r, seg, skip=[5], tilt=0.16)


def rock(l):
    g = Geo()
    seg = (2, 1, 1)[l]
    A = [((0.75, -0.75, 0.80), 0.70), ((-0.85, -0.45, 0.75), 0.74), ((-0.3, 0.9, 0.7), 0.76)]
    big = stone(1.30, 1.05, 0.86, A if l < 2 else A[:2], 0.15 if l < 2 else 0.11, seg)
    fn = lambda p, n, h, d: ("stone", h + 0.10 * sstep(0.55, 0.95, n.z), d)
    g.add(big.look("stone", 0.0, 0.92, ao=0.9, fn=fn))
    if l < 2:
        small = stone(0.62, 0.55, 0.42, [((0.7, 0.7, 0.8), 0.34)] if l == 0 else [], 0.09, seg).look("stone", 0.0, 0.55, ao=0.9, fn=fn)
        g.add(small.move((0.78, -0.30, 0), (0, 0, 28)))
    return g.cull(lambda c, n: c.z > -0.02)


def fence(l):
    g = Geo()
    for i, x in enumerate((-0.58, 0.58)):
        post = rbox(0.20, 0.20, 0.98 + 0.05 * i, (0.055, 0.055, 0.0)[l], (2, 1, 1)[l], taper=0.84, skip="b", tilt=(0.14, 0.14, 0.7)[l])
        g.add(post.look("wood", 0.0, 1.0, ao=0.9).lean((2.5, -3.5)[i], 'x').move((x, 0, 0)))
    for z, t, s in ((0.34, 1.2, 1), (0.70, -1.4, -1)) if l < 2 else ((0.54, 0, 1),):
        rail = rbox(2.0, 0.11, 0.185 if l < 2 else 0.30, 0.045 if l < 2 else 0.0, 1, tilt=0.16 if l < 2 else 0.5, z0=-0.09)
        g.add(rail.look("wood", -0.25, 0.95, ao=0.8, gain=1.05).move((0, -0.075, z), (0, t, 0)))
    return g


def ramp(l, W=3.8, L=6.0, H=1.5, power=1.7):
    """a take-off ramp by COURSE.json's numbers: 2 x halfWidth, length, lip height, height = H (s / L)^1.7. He rides in from +y
    and leaves over the lip at -y. The deck is straight across and true: only the trim is playful"""
    g = Geo()
    hz = lambda s: H * (max(0.0, s) / L) ** power
    n = (12, 8, 4)[l]
    for i in range(n):                                        # the planks
        s0, s1 = L * i / n, L * (i + 1) / n
        z0, z1 = hz(s0), hz(s1)
        a = math.atan2(z1 - z0, s1 - s0)
        ln = math.hypot(s1 - s0, z1 - z0) - (0.035 if l < 2 else 0.0)
        p = rbox(W - 0.16 if l < 2 else W, ln, 0.13,         # (their ends hide inside the cheeks)
                  0.035 if l < 2 else 0.0, 1, skip="blr" if l < 2 else "blrfk", tilt=0.03, z0=-0.13)
        hh = 0.72 if i % 2 else 0.52
        ink = "coral" if i == n - 1 and l < 2 else "wood"     # (the last plank carries the accent: here you take off)
        hh = 0.80 if ink == "coral" else hh
        p.look("wood", ao=0.0, fn=lambda q, n, h, d, hh=hh, ink=ink: (ink, hh, 0.85 * sstep(0.35, 0.9, abs(n.y)) if l < 2 else 0.0))
        g.add(p.move((0, L / 2 - (s0 + s1) / 2, (z0 + z1) / 2), (-math.degrees(a), 0, 0)))
    if l == 0:                                                # the dark under the gaps
        u = Geo()
        R = [[u.v((x, L / 2 - s, max(0.006, hz(s) - 0.075)), (0, 0.2, 1)) for x in (-W / 2 + 0.1, W / 2 - 0.1)] for s in [L / n - 0.08] + [L * k / n for k in range(2, n)]]
        for a, b in zip(R, R[1:]):
            u.quad(a[0], b[0], b[1], a[1])
        g.add(u.look("wood", ao=0.0, fn=lambda p, n, h, d: ("wood", 0.0, 0.95)))
    if l < 2:                                                 # two painted arrows: this way, and up
        for s0 in (2.0, 3.45):
            for x in (-1, 1):
                a, k = Geo(), 5 if l == 0 else 3
                rows = []
                for i in range(k + 1):
                    t = i / k
                    s = s0 + 0.95 * (1 - t)
                    rows.append([a.v((x * 1.05 * t, L / 2 - q, hz(q) + 0.02), (0, 0.25, 1)) for q in (s, s + 0.46)])
                for A, B_ in zip(rows, rows[1:]):
                    a.quad(A[0], A[1], B_[1], B_[0])
                g.add(a.look("cream", h=0.95, ao=0.0))
    m = (10, 6, 3)[l]
    curve = [(L * k / m, hz(L * k / m)) for k in range(m + 1)]
    for x in (-1, 1):                                         # the cheeks (closed sides) and a round rail on each edge
        o = [(1.25, 0.0), (L - 0.12, 0.0)] + [(min(s, L - 0.12), z - (0.06 if l == 2 else 0.015)) for s, z in reversed(curve) if s > 1.75]
        if x < 0:
            ch = extrude(round_outline(o, 0.0), 0.12, 0.03, tilt=0.05).look("wood", -0.5, 1.7, ao=0.8)
            ch.move((-W / 2 + 0.05, L / 2, 0), (0, 0, -90))
        else:
            ch = extrude([(-u, v, -a, b) for u, v, a, b in reversed(round_outline(o, 0.0))], 0.12, 0.03, tilt=0.05).look("wood", -0.5, 1.7, ao=0.8)
            ch.move((W / 2 - 0.05, L / 2, 0), (0, 0, 90))
        g.add(ch)
        rail = tube([(x * (W / 2 + 0.02), L / 2 - s, z + 0.045) for s, z in curve], (0.115, 0.115, 0.12)[l], (10, 7, 4)[l], dome=l < 2)
        g.add(rail.look("cream", -0.4, 1.8, ao=0.5))
    # the lip: one straight, level roll in the accent colour
    lip = tube([(-W / 2 - 0.18, -L / 2 - 0.03, H - 0.135), (W / 2 + 0.18, -L / 2 - 0.03, H - 0.135)], 0.15, (12, 8, 5)[l], dome=l < 2)
    g.add(lip.look("coral", H - 0.3, H + 0.08, ao=0.3))
    g.add(rbox(W - 0.2, 0.10, H - 0.12, 0.03, 1, skip="btk", tilt=0.05).look("wood", -0.1, 1.9, ao=0.8).move((0, -L / 2 + 0.12, 0)))
    if l == 0:                                                # how it stands, seen from the landing
        for x in (-1.45, 0.0, 1.45):
            g.add(rbox(0.26, 0.18, H - 0.12, 0.06, 1, taper=0.88, skip="btk").look("cream", -0.2, 1.7, ao=0.6).move((x, -L / 2 + 0.03, 0)))
    for i in range(len(g.mat)):
        g.mat[i] = "M_ToyWood"
    return g


# ------------------------------------------------------------------ the house
def frame(outline, w, depth, bevel, inner=True):
    """a rounded frame: the outline outside, the opening w further in"""
    g = Geo()
    R = lambda ins, y, f: [g.v((u - a * ins, y, v - b * ins), f(a, b)) for u, v, a, b in outline]
    side0, side1 = R(0.0, 0.0, lambda a, b: (a, 0, b)), R(0.0, -(depth - bevel), lambda a, b: (a, 0, b))
    f0 = R(bevel, -depth, lambda a, b: (a * 0.12, -1, b * 0.12))
    f1 = R(w - bevel, -depth, lambda a, b: (-a * 0.12, -1, -b * 0.12))
    g.strip(side0, side1), g.strip(side1, f0), g.strip(f0, f1)
    if inner:
        in0 = R(w, -(depth - bevel), lambda a, b: (-a, 0, -b))
        in1 = R(w, 0.0, lambda a, b: (-a, 0, -b))
        g.strip(f1, in0), g.strip(in0, in1)
    return g


def plate(outline, bevel, y=0.0, inset=0.0, out=0.0, foot=False):
    """a flat rounded panel (front and its bevel only); foot = its edge runs back to the wall"""
    g = Geo()
    o = [(u - a * inset, v - b * inset, a, b) for u, v, a, b in outline]
    r0 = [g.v((u - a * bevel, y - out, v - b * bevel), (a * 0.10, -1, b * 0.10)) for u, v, a, b in o]
    g.poly(r0)
    if bevel:
        r1 = [g.v((u, y if foot else y - out + bevel, v), (a, -0.15, b)) for u, v, a, b in o]
        g.strip(r0, r1)
    return g


def rect(w, h, r, seg, x=0.0, z=0.0):
    return round_outline([(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)], r, seg)


def circle(r, n, x=0.0, z=0.0):
    return [(x + r * math.cos(t), z + r * math.sin(t), math.cos(t), math.sin(t)) for t in (math.tau * k / n for k in range(n))]


def arch(w, h, n, x=0.0):
    a = [(x + w / 2 * math.cos(t), h - w / 2 + w / 2 * math.sin(t), math.cos(t), math.sin(t)) for t in (math.pi * k / n for k in range(n + 1))]
    return [(x - w / 2, 0.0, -1.0, 0.0), (x + w / 2, 0.0, 1.0, 0.0)] + a


def window(l, w, h, round_=False):
    """frame, warm-light glass and a thick cross; stands in the x-z plane, front -y, its middle at 0, 0"""
    g = Geo()
    o = circle(w / 2, (14, 8, 6)[l]) if round_ else rect(w, h, 0.17 if l < 2 else 0.0, 2 if l == 0 else 1)
    if l == 2:
        return g.add(plate(o, 0.03, out=0.05, foot=True).look("glass", -h / 2, h / 2, ao=0.0))
    if l == 0:
        g.add(frame(o, 0.115, 0.13, 0.035).look("sand", h=0.8, ao=0.3))
    else:
        g.add(plate(o, 0.04, out=0.10, foot=True).look("sand", h=0.8, ao=0.2))
    gl = plate(o, 0.0 if l == 0 else 0.02, inset=0.10 if l == 0 else 0.12, out=0.035 if l == 0 else 0.115, foot=l == 1)
    gl.look("glass", -h / 2, h / 2, ao=0.3 if l == 0 else 0.0, mat="M_ToyShiny")
    g.add(gl)
    if l == 0:
        for bw, bh in ((w - 0.16, 0.075), (0.075, h - 0.16)):
            g.add(plate(rect(bw, bh, 0.0, 1), 0.02, out=0.080 if bw > bh else 0.086).look("sand", h=0.85, ao=0.0))
    return g


def hut(l):
    """the forester's hut: round logs that cross at the corners, a big shingle roof, a coral door"""
    g = Geo()
    W, D, R, SP, Z0 = 3.10, 2.70, 0.215, 0.385, 0.20
    N = 5
    zt = Z0 + R + SP * (N - 1) + R                            # top of the log walls

    def log(a, b, sides):
        """a round log; its sawn ends are light and slightly domed"""
        a, b = V3(a), V3(b)
        t = (b - a).normalized()
        k = Geo().add(tube([a, b], R, sides, dome=False)).look("wood", ao=0.75, fn=lambda p, n, h, d: ("wood", 0.42 + 0.34 * n.z + 0.10 * math.sin(p.z * 23), d))
        u = t.orthogonal().normalized()
        w = t.cross(u)
        for e, s in ((a, -1), (b, 1)):
            c = Geo()
            rim = [c.v(e + (u * math.cos(q * math.tau / sides) + w * math.sin(q * math.tau / sides)) * R, t * s + (u * math.cos(q * math.tau / sides) + w * math.sin(q * math.tau / sides)) * 0.35) for q in range(sides)]
            if sides > 5:
                c.fan(c.v(e + t * s * 0.045, t * s), rim)
            else:
                c.poly(rim)
            k.add(c.look("sand", h=0.80, ao=0.25))
        return k
    o = 0.36
    if l < 2:
        sd = (8, 5)[l]
        for i in range(N):
            z = Z0 + R + SP * i
            for y in (-D / 2, D / 2):
                g.add(log((-W / 2 - o, y, z), (W / 2 + o, y, z), sd - (l == 0 and y > 0)))
            for x in (-W / 2, W / 2):
                g.add(log((x, -D / 2 - o, z + SP / 2), (x, D / 2 + o, z + SP / 2), sd))
        g.add(rbox(W + 0.62, D + 0.62, Z0 + 0.05, (0.08, 0.0)[l], 1, skip="b", tilt=0.05).look("stone", -0.1, 0.4, ao=0.7))
    else:
        g.add(rbox(W + 0.36, D + 0.36, zt, 0.0, 1, skip="bt").look("wood", -0.4, 2.8, ao=0.3))
    ax, az = W / 2 + 0.16, zt + 1.62                          # the roof's line: gently curved, 20 % over the walls
    P = [(0.0, az + 0.20)]
    for ln, a in ((0.98, 50), (0.98, 41), (0.98, 32)):
        x, z = P[-1]
        P.append((x + ln * math.cos(math.radians(a)), z - ln * math.sin(math.radians(a))))
    # the gable boards, up to the middle of the roof's thickness
    top = [(x, z) for x, z in P if x < ax]
    (x0, z0), (x1, z1) = top[-1], P[len(top)]
    top.append((ax, z0 + (z1 - z0) * (ax - x0) / (x1 - x0)))
    line = [(ax, zt - 0.16)] + [(x, z - 0.03) for x, z in reversed(top)] + [(-x, z - 0.03) for x, z in top[1:]] + [(-ax, zt - 0.16)]
    for s in (-1, 1):
        gb = Geo()
        gb.poly([gb.v((x, s * (D / 2 + 0.02), z), (0, s, 0)) for x, z in line])
        g.add(gb.look("wood", ao=0.3, fn=lambda p, n, h, d: ("wood", 0.80, d)))
    if l == 0:                                                # seams between the boards
        for s in (-1,):                                       # (the front only)
            for x in (-0.92, -0.46, 0.46, 0.92):
                hh = (az - zt) * (1 - abs(x) / ax) - 0.10
                q = Geo()
                y = s * (D / 2 + 0.028)
                a = [q.v((x + dx, y, zz), (0, s, 0)) for dx, zz in ((-0.018, zt), (0.018, zt), (0.018, zt + hh), (-0.018, zt + hh))]
                q.quad(*a)
                g.add(q.look("wood", h=0.0, ao=0.0))
    LY = D + 1.20
    if l < 2:
        for s in (-1, 1):
            for i in range(3):
                (x0, z0), (x1, z1) = P[i], P[i + 1]
                a = math.degrees(math.atan2(z0 - z1, x1 - x0))
                ln = math.hypot(x1 - x0, z1 - z0) + 0.13
                row = rbox(ln, LY + 0.06 * i, 0.20, (0.075, 0.0)[l], 1, skip="l" if l == 0 else "", tilt=0.10, z0=-0.10)
                row.look("slate2", h=(0.88, 0.70, 0.54)[i], ao=0.34)
                cx, cz = (x0 + x1) / 2 + 0.045 * math.cos(math.radians(a)), (z0 + z1) / 2 - 0.045 * math.sin(math.radians(a))
                row.move((0, 0, 0.045), (0, a + 4.0, 0)).move((cx, 0, cz))
                if s < 0:
                    row.move((0, 0, 0), (0, 0, 180))
                g.add(row)
        g.add(tube([(0, -LY / 2 - 0.10, az + 0.25), (0, LY / 2 + 0.10, az + 0.25)], 0.16, 6).look("wood", az, az + 0.45, ao=0.3))
    else:
        for s in (-1, 1):
            (x0, z0), (x1, z1) = P[0], P[3]
            a = math.degrees(math.atan2(z0 - z1, x1 - x0))
            row = rbox(math.hypot(x1 - x0, z1 - z0) + 0.16, LY, 0.36, 0.0, 1, z0=-0.24).look("slate2", h=0.62, ao=0.0)
            row.move((0, 0, 0), (0, a, 0)).move(((x0 + x1) / 2, 0, (z0 + z1) / 2 - 0.02))
            g.add(row if s > 0 else row.move((0, 0, 0), (0, 0, 180)))
    # the door, half as big again as a real one
    dx, fy = -0.52, -D / 2 - R + 0.06
    out = arch(1.32, 1.92, (6, 4, 3)[l], dx)
    zz = Z0 + 0.04 if l < 2 else 0.0
    if l == 0:
        g.add(frame(out, 0.16, 0.20, 0.045, inner=False).move((0, fy, zz)).look("cream", 0.0, 2.2, ao=0.3))
    elif l == 1:
        g.add(plate(out, 0.05, out=0.17, foot=True).cull(lambda c, n: c.z > 0.004).move((0, fy, zz)).look("cream", 0.0, 2.2, ao=0.3))   # (no underside: it stands on the step)
    leaf = plate(out, (0.0, 0.0, 0.03)[l], inset=0.15 if l < 2 else 0.05, out=(0.120, 0.178, 0.05)[l], foot=l == 2)
    g.add(leaf.move((0, fy, zz)).look("coral", 0.0, 2.1, ao=0.6))
    if l == 0:                                                # a heart, cut into the door
        H = [(0.0, -0.17), (0.15, -0.02), (0.165, 0.09), (0.09, 0.145), (0.0, 0.085), (-0.09, 0.145), (-0.165, 0.09), (-0.15, -0.02)]
        q = Geo()
        q.fan(q.v((dx, fy - 0.1245, zz + 1.33), (0, -1, 0)), [q.v((dx + u, fy - 0.1245, zz + 1.33 + v), (0, -1, 0)) for u, v in H])
        g.add(q.look("cream", h=0.9, ao=0.0))
    if l < 2:
        g.add(lathe([(0.09, -0.06), (0.09, 0.05), (0, 0.09)], (6, 5)[l]).move(rot=(90, 0, 0)).look("cream", h=0.75, ao=0.0, mat="M_ToyShiny").move((dx + 0.36, fy - 0.172, zz + 0.88)))
        g.add(rbox(1.56, 0.66, 0.17, 0.05, 1, skip="bk", tilt=0.06).look("stone", -0.1, 0.3, ao=0.6).move((dx, fy - 0.36, 0)))
    g.add(window(l, 0.90, 0.88).move((0.86, fy + 0.01, 1.30)))
    g.add(window(l, 0.66, 0.66, True).move((0.0, -D / 2 - 0.02, zt + 0.62)))
    for s in (-1, 1):
        w = window(l, 1.0, 0.88).move((0, 0, 0), (0, 0, 90 * s))
        g.add(w.move((s * (W / 2 + R - 0.05), 0.05, 1.34)))
    if l < 2:
        ch = Geo()
        ch.add(rbox(0.52, 0.52, 1.45, 0.075, 1, taper=1.12, skip="bt").look("stone", 0.2, 1.5, ao=0.6))
        ch.add(rbox(0.76, 0.76, 0.20, 0.06, 1, tilt=0.08, z0=1.38).look("stone", h=0.95, ao=0.3))
        g.add(ch.lean(5, 'x').move((0.95, 0.62, 2.70)))
    else:
        g.add(rbox(0.62, 0.62, 1.6, 0.0, 1, skip="b").look("stone", h=0.45, ao=0.0).move((1.0, 0.62, 2.70)))
    return g


# ------------------------------------------------------------------ the trail
TW, BW, BH = 2.30, 0.55, 0.24                                 # COURSE.json trail: half the ridden width, the border's width and height
BORDER = os.environ.get("TOY_BORDER", "cream")
HILL = lambda d: 0.60 * sstep(TW + BW, 12.0, d) + 0.0         # the ground rises softly away from the trail


def trail(length, l, at=None, wide=9.5, stripe=4.0, part="all"):
    """sand with a lighter middle, a raised round turf border, mown stripes across. s runs with the rider (0 .. length).
    part = trail (sand and border) or grass alone;
    at(s) -> (x, y, heading, height) puts it on a curve; without it a straight piece along -y, its middle at the origin"""
    curved = at is not None
    at = at or (lambda s: (0.0, length / 2 - s, 0.0, 0.0))
    # half a cross-section: (distance, height, normal across, normal up, what)
    B = [(TW + BW * a, BH * b, na, nb, w) for a, b, na, nb, w in (
        (0.0, 0.0, -0.5, 1.0, "edge"), (0.07, 0.42, -0.95, 0.30, "in"), (0.24, 0.86, -0.55, 0.85, "roll"), (0.5, 1.0, 0.0, 1.0, "roll"),
        (0.76, 0.86, 0.55, 0.85, "roll"), (0.93, 0.42, 0.90, 0.45, "out"), (1.0, 0.0, 0.35, 1.0, "foot"))]
    if l == 1:
        B = [B[0], B[1], B[3], B[5], B[6]]
    elif l == 2:
        B = [B[0], B[3], B[6]]
    half = [(0.0, 0.0, 0.0, 1.0, "mid"), (TW * 0.55, 0.0, 0.0, 1.0, "sand"), (TW * 0.90, 0.0, 0.0, 1.0, "side")][:(3, 3, 1)[l]] + B
    far = [x for x in ((3.4, 4.4, 5.8, 7.5, 10.0, 14.0) if l == 0 else (3.6, 6.0) if l == 1 else ()) if x < wide - 0.5] + [wide]
    for d in far:
        e = 0.05
        half.append((d, HILL(d), -(HILL(d + e) - HILL(d - e)) / (2 * e), 1.0, "grass"))
    cols = [(-d, h, -a, b, w) for d, h, a, b, w in reversed(half[1:])] + half
    m = 4 if curved else 1
    rows = []
    n = int(round(length / stripe))
    for k in range(n):                                        # (every stripe has its own points: a colour change inside a thin strip sparkles far away)
        a, b = k * stripe, (k + 1) * stripe
        rows.append([a + stripe * q / m for q in range(m + 1)])
    g = Geo()

    def col(w, d, k):
        odd = k % 2
        if w == "mid":
            return "path", 0.76, 0.0                              # (no stripes on the sand: the sun patches are enough)
        if w == "sand":
            return "path", 0.62, 0.0
        if w == "side":
            return "path", 0.42, 0.0
        if w == "edge":
            return "path", 0.20, 0.34
        if BORDER == "cream" and w in ("in", "roll", "out"):
            return "cream", {"in": 0.12, "roll": 0.85, "out": 0.30}[w], {"in": 0.22, "roll": 0.0, "out": 0.12}[w]
        if w == "in":
            return "grass2", 0.20, 0.30
        if w == "roll":
            return "lime", 0.95, 0.0
        if w == "out":
            return "lime", 0.50, 0.12
        r = "grass2" if odd else "lime"
        if w == "foot":
            return r, 0.30, 0.34
        return r, 0.55 + 0.05 * sstep(3, 8, abs(d)), 0.0
    for k, ss in enumerate(rows):
        lines = []
        for s in ss:
            x, y, a, z = at(s)
            c, sn = math.cos(a), math.sin(a)
            ln = []
            for d, h, na, nb, w in cols:                      # (d to the rider's left = +x of the game)
                i = g.v((x + c * d, y + sn * d, z + h), (c * na, sn * na, nb))
                q = col(w, d, k)
                g.M[i] = (q[0], 0, 1, 0.0, 1.0, 0.5, lambda p, n, h, dk, q=q: q)
                ln.append(i)
            lines.append(ln)
        for A, B_ in zip(lines, lines[1:]):
            for i in range(len(A) - 1):
                grass = abs(cols[i][0] + cols[i + 1][0]) / 2 > TW + BW
                if part == "all" or grass == (part == "grass"):
                    g.quad(A[i], A[i + 1], B_[i + 1], B_[i])
    return g


# ------------------------------------------------------------------ build
PIECES = {"forest_tree_round_01": tree, "forest_pine_01": pine, "forest_birch_01": birch, "forest_bush_01": bush, "forest_fern_01": fern,
          "forest_flowers_01": flowers, "forest_mushrooms_01": mushrooms, "forest_tuft_01": tuft, "forest_stump_01": stump, "forest_rock_01": rock,
          "forest_fence_01": fence, "forest_hut_01": hut, "forest_ramp_01": ramp, "forest_trail_12m": lambda l: trail(12.0, l, wide=6.0)}
MATERIAL = {"forest_rock_01": "M_ToyStone", "forest_fence_01": "M_ToyWood", "forest_stump_01": "M_ToyWood"}
LOD_FROM = {"tree": (30, 65), "pine": (30, 65), "birch": (30, 65), "hut": (30, 65), "ramp": (30, 65), "": (18, 40)}    # metres from the camera where LOD1 and LOD2 begin
# the shade each piece puts on the ground, as Coder 3's makeShade().add(x, z, r, h, { rx, rz }) wants it: crown radius, top; long things: half sizes
SHADOW = {"forest_tree_round_01": dict(r=1.45, h=4.2), "forest_pine_01": dict(r=1.40, h=5.4), "forest_birch_01": dict(r=1.15, h=5.7), "forest_bush_01": dict(r=0.75, h=0.95),
          "forest_fern_01": dict(r=0.50, h=0.5), "forest_flowers_01": dict(r=0.40, h=0.4), "forest_mushrooms_01": dict(r=0.32, h=0.32), "forest_tuft_01": dict(r=0.18, h=0.2),
          "forest_stump_01": dict(r=0.55, h=0.6), "forest_rock_01": dict(r=0.72, h=0.95), "forest_fence_01": dict(r=0.45, h=1.0, rx=1.02, rz=0.16),
          "forest_hut_01": dict(r=1.9, h=4.2, rx=2.1, rz=2.0), "forest_ramp_01": dict(r=0.8, h=1.5, rx=2.0, rz=2.9)}


def sample_path():
    """the preview's curved trail: straight past the pieces, then a soft S up a low hill"""
    ds, L = 0.5, 108.0
    pts, x, y, a = [], 0.0, 9.0, 0.0
    for i in range(int(L / ds) + 2):
        s = i * ds
        pts.append((x, y, a, 1.55 * sstep(24, 66, s)))
        k = 0.0 if s < 20 else 0.034 * math.sin((s - 20) / 26 * math.pi) * (1 if s < 72 else 0.4)
        a += k * ds
        x += math.sin(a) * ds                                 # (heading 0 = -y)
        y += -math.cos(a) * ds

    def at(s):
        i = min(len(pts) - 2, max(0, int(s / ds)))
        t = s / ds - i
        return tuple(p + (q - p) * t for p, q in zip(pts[i], pts[i + 1]))
    return at, L


def layout(at):
    """(piece, s along the trail from the rider, distance to the side (+ = his left), turn, size): a real forest from the rider's camera"""
    R, taken = [], []
    rnd = random.Random(12)

    def put(n, s, d, turn=0, size=1.0, r=0.0):
        x, y, a, z = at(s + 9.0)
        c, sn = math.cos(a), math.sin(a)
        h = HILL(abs(d)) if abs(d) > TW + BW else 0.0
        far = next(v for k, v in LOD_FROM.items() if k in n)
        cam = s + 8.0
        px, py = x + c * d, y + sn * d
        if r:
            taken.append((px, py, r))
        R.append(dict(piece=n, lod=0 if cam < far[0] else 1 if cam < far[1] else 2, x=round(px, 3), y=round(z + h, 3), z=round(-py, 3),
                      turn=round(turn + math.degrees(a), 1), size=round(size, 3)))

    def free(s, d, r):
        x, y, a, z = at(s + 9.0)
        px, py = x + math.cos(a) * d, y + math.sin(a) * d
        return all((px - q[0]) ** 2 + (py - q[1]) ** 2 > (r + q[2]) ** 2 for q in taken)
    T, N, C, B, E, W, M, U, S, K, F, H, P = ("forest_" + n for n in ("tree_round_01", "pine_01", "birch_01", "bush_01", "fern_01", "flowers_01", "mushrooms_01", "tuft_01",
                                                                    "stump_01", "rock_01", "fence_01", "hut_01", "ramp_01"))
    # beside him: small things in threes, 4 m apart
    put(E, 6.4, 3.45, 30, 1.0), put(U, 5.4, -3.2, 60), put(S, 9.4, -3.95, 160, 1.0, 0.7), put(M, 8.4, -3.35, 200, 1.0), put(E, 10.4, -3.5, 80, 0.95)
    put(W, 9.2, 3.40, 190, 1.1), put(B, 10.8, 4.05, 170, 1.15, 0.9), put(U, 12.2, 3.25, 10, 1.1)
    for i in range(3):
        put(F, 13.6 + 2.0 * i, 3.35, -90, 1, 0.8)
    put(K, 13.6, -3.75, 200, 0.95, 0.8), put(E, 14.9, -3.35, 10, 1.1), put(U, 12.6, -3.2, 100), put(W, 16.6, -3.35, 165, 1.0), put(E, 17.8, -3.7, 140, 1.15)
    put(P, 19.0, 0, 0)
    put(H, 27.5, -7.4, 140, 1.0, 3.3)
    put(B, 21.0, 3.9, 30, 1.1, 0.9), put(E, 22.6, 3.4, 40), put(E, 22.4, -3.5, 40), put(M, 23.4, 3.3, 40, 1.2), put(U, 24.5, -3.2, 0), put(B, 30.5, 3.9, 0, 1.2, 0.9), put(K, 34.5, 4.1, 0, 1.15, 0.8)
    # the trees by hand near him, then rows that close behind them
    for n, s, d, t, z in ((N, 13.0, -6.3, 0, 1.25), (T, 14.0, 6.4, 200, 1.25), (C, 17.6, 5.5, 30, 1.15), (N, 17.6, -9.4, 60, 1.35), (N, 21.4, 6.6, 120, 1.4), (N, 9.0, 6.9, 40, 1.3), (C, 8.6, -6.2, 0, 1.2),
                          (T, 25.6, 5.9, 90, 1.3), (C, 29.4, 5.6, 200, 1.25), (N, 33.0, 6.4, 10, 1.45), (N, 34.5, -5.9, 100, 1.35), (T, 38.0, -6.4, 20, 1.3)):
        put(n, s, d, t, z, 1.05 * z)
    for s, d, r in ((17.5, -5.8, 1.6), (21.5, -6.4, 2.4), (24.0, -10.5, 1.6)):                 # (a small clearing: the hut stays in sight)
        x, y, a, z = at(s + 9.0)
        taken.append((x + math.cos(a) * d, y + math.sin(a) * d, r))
    for lo, hi, step, big in ((5.5, 7.2, 3.6, 1.25), (8.4, 10.6, 3.5, 1.35), (11.8, 14.8, 3.8, 1.45), (16.0, 20.0, 4.6, 1.6)):
        for side in (-1, 1):
            s = -2.0 + rnd.random() * step
            while s < 92:
                d = side * (lo + rnd.random() * (hi - lo))
                size = big * (0.90 + 0.26 * rnd.random())
                n = rnd.choices((N, T, C), (5, 3, 2) if side < 0 else (3, 3, 4))[0]
                if free(s, d, 1.05 * size):
                    put(n, s, d, rnd.random() * 360, size, 1.05 * size)
                s += step * (0.75 + 0.6 * rnd.random())
    # ferns, bushes and tufts at their feet
    s = 24.0
    while s < 62:
        for side in (-1, 1):
            n, d = rnd.choice((E, E, B, U, W)), side * (3.5 + 1.5 * rnd.random())
            if free(s, d, 0.5):                               # (flowers look at the rider)
                put(n, s, d, 180 + 60 * (rnd.random() - 0.5) if n == W else rnd.random() * 360, 0.95 + 0.4 * rnd.random(), 0.5)
        s += 1.7
    return R


def main(out):
    os.makedirs(out, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    col = bpy.context.scene.collection
    objs, info = [], {}
    for name, fn in PIECES.items():
        t, d = [], None
        for l in range(3):
            g = fn(l)
            if name in MATERIAL:
                g.mat = [MATERIAL[name]] * len(g.mat)
            ob = to_object(g, name + ("", "_LOD1", "_LOD2")[l], col, {"reach": 0.9 if any(k in name for k in ("tree", "hut", "pine", "birch")) else 0.45}, stands="trail" not in name)
            objs.append(ob)
            t.append(tris(ob))
            d = d or [round(x, 2) for x in ob.dimensions]
        over = [a for a, b in zip(t, LIMIT[name]) if a > b]
        info[name] = dict(tris=t, limit=LIMIT[name], size_xyz_m=[d[0], d[2], d[1]], verts=[len(o.data.vertices) for o in objs[-3:]],
                          shadow=SHADOW.get(name), lod_from=next(v for k, v in LOD_FROM.items() if k in name))
        print("TOY", name, t, "limit", LIMIT[name], "OVER" if over else "ok", d)
    export(objs, os.path.join(out, "forest-kit-full.glb"))
    with open(os.path.join(out, "kit.json"), "w") as f:
        json.dump(info, f, indent=1)
    at, L = sample_path()

    def curve(s):
        return at(s)
    gr = [to_object(trail(L, 0, at=curve, wide=26.0, part=p), p, col) for p in ("grass", "trail")]
    export(gr, os.path.join(out, "ground-sample.glb"))
    with open(os.path.join(out, "layout-sample.json"), "w") as f:
        json.dump(dict(items=layout(at)), f)
    print("TOY ground", [tris(o) for o in gr], "pieces in the picture", len(layout(at)))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
