"""Toy Trail, style sample in the Sunny Meadow colours (Blender C).

  blender -b --factory-startup -P toy_meadow.py -- <out_dir>
-> <out_dir>/meadow-kit-full.glb  every piece with _LOD1 and _LOD2 (own nodes, origin at the bottom centre)
   <out_dir>/kit.json              triangles, sizes and the soft shadow of each piece
   <out_dir>/ground-sample.glb, layout-sample.json   the curved trail and the places for the preview picture (not for the game)
"""
import json
import math
import os
import sys

import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toy_lib import (V3, Geo, balls, export, extrude, lathe, mix, rbox, round_outline, rpoly, sstep, to_object, tris,
                     tube)

LIMIT = {                                                     # triangles close / medium / far (the guide's tables)
    "meadow_tree_round_01": (600, 300, 120), "meadow_bush_01": (220, 110, 50), "meadow_rock_01": (400, 200, 80),
    "meadow_fence_01": (400, 200, 80), "meadow_house_01": (1800, 800, 200), "meadow_ramp_01": (1500, 700, 250),
    "meadow_flowers_01": (540, 270, 100), "meadow_tuft_01": (30, 15, 6), "meadow_trail_12m": (2700, 1350, 360)}    # (12 x 12 m = nine ground modules)


# ------------------------------------------------------------------ plants
def puffs(ramp, S, own=0.55):
    """each soft ball keeps a little of its own light top and dark foot, so the crown reads as balls, not as one lump"""
    def f(p, n, h, d):
        c = min(S, key=lambda s: (p - V3(s[:3])).length - s[3])
        return ramp, h * (1 - own) + own * ((p.z - c[2]) / c[3] * 0.46 + 0.52), d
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
    head.look(ramp, ao=0.0, fn=lambda p, n, h_, d: (ramp, 0.42 + 0.55 * min(1, math.hypot(p.x, p.y) / r) if n.z > 0 else 0.1,
                                            0.30 * (1 - min(1, math.hypot(p.x, p.y) / (r * 0.6))) if n.z > 0 else 0.15))
    if l < 2:
        b = Geo()
        b.fan(b.v((0, 0, 0.082), (0, 0, 1)), [b.v((r * 0.42 * math.cos(k * math.tau / 7), r * 0.42 * math.sin(k * math.tau / 7), 0.010),
                                                  (math.cos(k * math.tau / 7), math.sin(k * math.tau / 7), 0.5)) for k in range(7 if l == 0 else 5)] if l == 0 else
              [b.v((r * 0.42 * math.cos(k * math.tau / 5), r * 0.42 * math.sin(k * math.tau / 5), 0.010), (math.cos(k * math.tau / 5), math.sin(k * math.tau / 5), 0.5)) for k in range(5)])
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
    g.add(mushroom(l, 1.12, 20, 5).move((-0.20, 0.06, 0)))
    g.add(mushroom(min(2, l), 0.68, 130, -9).move((-0.52, -0.14, 0)))
    for i, (x, y, h, r, le, tu, s) in enumerate(((0.26, 0.05, 0.60, "coral", 4, 10, 1.05), (0.53, -0.08, 0.44, "cream", 9, -14, 0.95),
                                                 (0.10, -0.26, 0.34, "cream", -7, 6, 0.85))):
        g.add(flower(l, r, h, le, tu, s).move((x, y, 0)))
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


def house(l):
    g = Geo()
    WB, WT, D, E, Z0 = 3.05, 3.42, 3.0, 2.16, 0.0              # width at the ground and at the eaves, depth, eaves
    kx = (WT - WB) / 2 / E
    apex = 3.82
    sl = V3((apex - E, 0, WT / 2 - 0.03)).normalized()
    walls = rpoly([((1, 0, -kx), WB / 2), ((-1, 0, -kx), WB / 2), ((0, 1, 0), D / 2), ((0, -1, 0), D / 2), (sl, sl.z * apex),
                   ((-sl.x, 0, sl.z), sl.z * apex), ((0, 0, -1), 0.0)], 0.13, (2, 1, 1)[l], skip=[6, 4, 5], tilt=0.05)
    g.add(walls.look("cream", -0.55, 3.3, ao=0.45))
    if l < 2:
        g.add(rbox(WB + 0.20, D + 0.20, 0.30, 0.09, 1, skip="b", tilt=0.05).look("stone", -0.1, 0.5, ao=0.7))
    # the roof: three thick rows a side, flatter toward the eaves (a gently curved roof), 15 % over the walls
    P = [(0.0, 4.06)]
    for ln, a in ((0.90, 54), (0.92, 44), (0.98, 33)):
        x, z = P[-1]
        P.append((x + ln * math.cos(math.radians(a)), z - ln * math.sin(math.radians(a))))
    LY = D + 0.96
    if l < 2:
        for s in (-1, 1):
            for i in range(3):
                (x0, z0), (x1, z1) = P[i], P[i + 1]
                a = math.degrees(math.atan2(z0 - z1, x1 - x0))
                ln = math.hypot(x1 - x0, z1 - z0) + 0.13
                row = rbox(ln, LY + 0.05 * i, 0.20, 0.075, 2 if (l == 0 and i == 2) else 1, skip="", tilt=0.10, z0=-0.10)
                row.look("coral", h=(0.92, 0.76, 0.60)[i], ao=0.34)
                # (each row's lower edge rests on the next one)
                cx, cz = (x0 + x1) / 2 + 0.045 * math.cos(math.radians(a)), (z0 + z1) / 2 - 0.045 * math.sin(math.radians(a))
                row.move((0, 0, 0.045), (0, a + 4.0, 0)).move((cx, 0, cz))
                if s < 0:
                    row.move((0, 0, 0), (0, 0, 180))
                g.add(row)
    else:
        for s in (-1, 1):
            (x0, z0), (x1, z1) = P[0], P[3]
            a = math.degrees(math.atan2(z0 - z1, x1 - x0))
            row = rbox(math.hypot(x1 - x0, z1 - z0) + 0.16, LY, 0.36, 0.0, 1, z0=-0.24).look("coral", h=0.62, ao=0.0)
            row.move((0, 0, 0), (0, a, 0)).move(((x0 + x1) / 2, 0, (z0 + z1) / 2 - 0.02))
            g.add(row if s > 0 else row.move((0, 0, 0), (0, 0, 180)))
    if l < 2:
        g.add(tube([(0, -LY / 2 - 0.07, 4.11), (0, LY / 2 + 0.07, 4.11)], 0.165, (12, 8)[l]).look("coral", 3.9, 4.27, ao=0.3, gain=1.0))
    # the door, half as big again as a real one
    dx, fy = -0.62, -D / 2
    out = arch(1.36, 2.02, (8, 5, 3)[l], dx)
    if l == 0:
        g.add(frame(out, 0.17, 0.21, 0.045).move((0, fy, 0)).look("sand", 0.0, 2.2, ao=0.3))
    elif l == 1:
        g.add(plate(out, 0.05, out=0.17, foot=True).move((0, fy, 0)).look("sand", 0.0, 2.2, ao=0.3))
    leaf = plate(out, (0.03, 0.0, 0.03)[l], inset=0.16 if l < 2 else 0.05, out=(0.125, 0.178, 0.05)[l], foot=l == 2)
    g.add(leaf.move((0, fy, 0)).look("sky", 0.0, 2.1, ao=0.6))
    if l == 0:
        for z, h in ((0.62, 0.62), (1.36, 0.50)):             # two raised panels
            g.add(plate(rect(0.66, h, 0.12 if z < 1 else [0.10, 0.10, 0.26, 0.26], 3, dx, z), 0.03, out=0.155).move((0, fy, 0)).look(
                "sky", z - h, z + h * 0.6, ao=0.0, gain=1.06))
    if l < 2:
        knob = balls([(0, 0, 0, 0.095)], 2, one=0.0) if l == 0 else lathe([(0.09, -0.07), (0.09, 0.05), (0, 0.09)], 5).move(rot=(90, 0, 0))
        g.add(knob.look("cream", h=0.75, ao=0.0, mat="M_ToyShiny").move((dx + 0.36, fy - 0.215, 0.98)))
        g.add(rbox(1.60, 0.62, 0.17, 0.05, 1, skip="bk", tilt=0.06).look("stone", -0.1, 0.3, ao=0.6).move((dx, fy - 0.36, 0)))
    # windows: one beside the door, a round one in the gable, one on each side
    g.add(window(l, 0.92, 0.98).move((0.86, fy, 1.30)))
    g.add(window(l, 0.74, 0.74, True).move((0.0, fy, 2.80)))
    lean = math.degrees(math.atan(kx))
    for s in (-1, 1):
        w = window(l, 1.02, 0.98).move((0, 0, 0), (0, 0, 90 * s))                  # (front now looks to +-x)
        g.add(w.move((0, 0, 0), (0, -lean * -s, 0)).move((s * (WB / 2 + kx * 1.28), 0.10, 1.28)))
    # a crooked chimney
    if l < 2:
        ch = Geo()
        ch.add(rbox(0.52, 0.52, 1.35, 0.075, 1, taper=1.14, skip="b").look("stone", 0.2, 1.5, ao=0.6))
        ch.add(rbox(0.78, 0.78, 0.22, 0.07, 1, tilt=0.08, z0=1.27).look("coral", 1.2, 1.5, ao=0.4))
        g.add(ch.lean(6, 'x').move((0.92, 0.62, 2.75)))
    else:
        g.add(rbox(0.62, 0.62, 1.5, 0.0, 1, skip="b").look("stone", h=0.45, ao=0.0).move((0.98, 0.62, 2.75)))
    return g


# ------------------------------------------------------------------ the trail
TW, BW, BH = 2.30, 0.55, 0.24                                 # COURSE.json trail: half the ridden width, the border's width and height
BORDER = os.environ.get("TOY_BORDER", "cream")
HILL = lambda d: 0.60 * sstep(TW + BW, 12.0, d) + 0.0         # the meadow rises softly away from the trail


def trail(length, l, at=None, wide=9.5, stripe=4.0):
    """sand with a lighter middle, a raised round turf border, mown stripes across. s runs with the rider (0 .. length).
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
            return "path", 0.84 - 0.20 * odd, 0.0
        if w == "sand":
            return "path", 0.68 - 0.18 * odd, 0.0
        if w == "side":
            return "path", 0.48 - 0.14 * odd, 0.0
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
            g.strip(A, B_, closed=False)
    return g


# ------------------------------------------------------------------ build
PIECES = {"meadow_tree_round_01": tree, "meadow_bush_01": bush, "meadow_rock_01": rock, "meadow_fence_01": fence,
          "meadow_house_01": house, "meadow_ramp_01": ramp, "meadow_flowers_01": flowers, "meadow_tuft_01": tuft,
          "meadow_trail_12m": lambda l: trail(12.0, l, wide=6.0)}
MATERIAL = {"meadow_rock_01": "M_ToyStone", "meadow_fence_01": "M_ToyWood"}
# the soft shadow each piece puts on the ground: contact patch (half sizes x, z) and, for tall ones, the sun's shadow:
# half sizes, height of its middle (the code slides it away from the sun by height / tan 45 deg)
LOD_FROM = {"tree": (30, 65), "house": (30, 65), "ramp": (30, 65), "": (18, 40)}    # metres from the camera where LOD1 and LOD2 begin
SHADOW = {"meadow_tree_round_01": ((0.62, 0.62), (1.25, 1.20, 2.6)), "meadow_bush_01": ((0.80, 0.55), (0.70, 0.50, 0.40)),
          "meadow_rock_01": ((0.95, 0.70), (0.70, 0.55, 0.42)), "meadow_fence_01": ((1.05, 0.20), (1.00, 0.16, 0.55)),
          "meadow_house_01": ((1.95, 1.85), (1.80, 1.90, 1.9)), "meadow_ramp_01": ((2.10, 3.10), (1.95, 2.20, 0.70)),
          "meadow_flowers_01": ((0.62, 0.36), None), "meadow_tuft_01": ((0.20, 0.20), None)}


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
    """(piece, s along the trail from the rider, distance to the side (+ = his left), turn, size)"""
    R = []

    def put(n, s, d, turn=0, size=1.0, lod=0):
        x, y, a, z = at(s + 9.0)
        c, sn = math.cos(a), math.sin(a)
        h = HILL(abs(d)) if abs(d) > TW + BW else 0.0
        R.append(dict(piece=n, lod=lod, x=round(x + c * d, 3), y=round(z + h, 3), z=round(-(y + sn * d), 3),
                      turn=round(turn + math.degrees(a), 1), size=size, tilt=0))
    T, B, K, F, H, P, W, U = ("meadow_" + n for n in ("tree_round_01", "bush_01", "rock_01", "fence_01", "house_01", "ramp_01", "flowers_01", "tuft_01"))
    put(U, 6.3, 3.15, 60), put(W, 8.6, 3.45, 190, 1.15), put(K, 9.6, -3.55, 200, 0.95), put(U, 8.2, -3.15, 0, 1.15)
    for i in range(3):
        put(F, 12.6 + 2.0 * i, 3.35, -90)
    put(B, 13.0, -3.75, 170, 1.25), put(U, 11.5, -3.2, 100), put(W, 15.4, -3.4, 165, 1.1)
    put(P, 19.0, 0, 0)
    put(T, 18.6, 5.2, 200), put(T, 33.0, -7.0, 20, 1.08), put(B, 20.0, 3.7, 30, 1.1)
    put(H, 25.5, -6.6, 128)
    put(K, 23.0, 3.7, 60, 0.9), put(U, 18.2, -3.3, 10), put(B, 18.6, -4.0, 80, 0.8), put(U, 22.0, 3.3, 40)
    put(T, 27.0, 6.2, 90, 1.2, 0), put(T, 31.0, 8.4, 250, 0.95), put(T, 34.5, -10.4, 10, 1.15, 1), put(T, 30.0, -11.6, 80, 1.3)
    for i in range(4):
        put(F, 30.0 + 2.0 * i, -3.5, -90, 1, 1)
    put(B, 34.0, 3.9, 0, 1.2, 1), put(K, 38.0, 4.2, 0, 1.2, 1)
    for i, (s, d, z) in enumerate(((39, 6.6, 1.1), (44, 9.0, 1.3), (43, -6.2, 1.0), (48, -8.4, 1.25), (53, 6.4, 1.1), (57, 9.2, 1.3), (60, -6.8, 1.2),
                                   (66, 7.0, 1.15), (69, -8.6, 1.35), (73, 8.2, 1.2), (77, -6.6, 1.1), (84, 7.4, 1.25), (88, -8.0, 1.2))):
        put(T, s, d, i * 67, z, 2 if s > LOD_FROM["tree"][1] else 1)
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
            ob = to_object(g, name + ("", "_LOD1", "_LOD2")[l], col, {"reach": 0.9 if "tree" in name or "house" in name else 0.45}, stands="trail" not in name)
            objs.append(ob)
            t.append(tris(ob))
            d = d or [round(x, 2) for x in ob.dimensions]
        over = [a for a, b in zip(t, LIMIT[name]) if a > b]
        info[name] = dict(tris=t, limit=LIMIT[name], size_xyz_m=[d[0], d[2], d[1]], verts=[len(o.data.vertices) for o in objs[-3:]],
                          shadow=SHADOW.get(name), lod_from=next(v for k, v in LOD_FROM.items() if k in name))
        print("TOY", name, t, "limit", LIMIT[name], "OVER" if over else "ok", d)
    export(objs, os.path.join(out, "meadow-kit-full.glb"))
    with open(os.path.join(out, "kit.json"), "w") as f:
        json.dump(info, f, indent=1)
    at, L = sample_path()

    def curve(s):
        return at(s)
    gr = to_object(trail(L, 0, at=curve, wide=26.0), "ground", col)
    export([gr], os.path.join(out, "ground-sample.glb"))
    with open(os.path.join(out, "layout-sample.json"), "w") as f:
        json.dump(dict(items=layout(at)), f)
    print("TOY ground", tris(gr))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
