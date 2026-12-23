"""PADDLING, what people built in the fjord (Blender D): the footbridge over the narrows (s 366), the boathouse with its slipway and the jetty (left, s 62).
    blender -b --factory-startup -P wood.py -- <out> [bridge] [boathouse]        needs <out>/land.glb"""
import math
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from vol import hexl  # noqa: E402
from land import Land, Strip, shore  # noqa: E402
from pdl import UP, join, face, mesh, lerp, unit, sweep, tube, ring, slab, grid, write_glb, tidy, move, rot, facet  # noqa: E402
MATS = {"M_ToyWood": {}, "M_ToyStone": {}, "M_ToySnow": {}, "M_ToyShiny": {}, "M_ToyGlow": {}}
WOOD, WOOD2, WOODD = hexl("#DFA05C"), hexl("#C07C40"), hexl("#7E4A28")
SNOW, SNOW_A = hexl("#F6FAFF"), hexl("#BFD2EE")
RED, RED2, CREAM = hexl("#F0593C"), hexl("#CC3F2E"), hexl("#FFF3DC")
GOLD, CORAL, PURPLE, GREEN, WARM = hexl("#FFC22E"), hexl("#FF5F57"), hexl("#7A3FE0"), hexl("#3FC463"), hexl("#FFD98A")


class Bag:
    def __init__(self):
        self.L = {}

    def add(self, mat, *m):
        for q in m:
            if q is not None and len(q[3]):
                self.L.setdefault(mat, []).append([np.asarray(q[0], float), np.asarray(q[1], float), np.asarray(q[2], float), np.asarray(q[3])])

    def out(self, S):
        return [(m, tidy(S.bend(join(v)))) for m, v in self.L.items()]


def beam(a, b, w, h, col, dark=0.62, drop="", up=UP, ends=True):
    """a squared timber from a to b: light on top, darker below. w = across, h = high. drop: t(op), u(nder), l, r"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = unit(b - a)
    s = unit(np.cross(t, up))
    o = np.cross(s, t)
    s, o, col = s * w / 2, o * h / 2, np.asarray(col, float)
    L = []
    for k, n, c1, c2, q in (("t", o, 1.1, 1.1, (o - s, o + s)), ("u", -o, dark * 0.8, dark * 0.8, (-o + s, -o - s)), ("r", s, 1.0, dark, (o + s, -o + s)), ("l", -s, 1.0, dark, (o - s, -o - s))):
        if k not in drop:
            L.append(face(mesh([a + q[0], b + q[0], b + q[1], a + q[1]], unit(n), [col * c1, col * c1, col * c2, col * c2], [(0, 1, 2), (0, 2, 3)])))
    if ends:
        for e, n in ((a, -t), (b, t)):
            L.append(face(mesh([e + o - s, e + o + s, e - o + s, e - o - s], n, col * 0.88, [(0, 1, 2), (0, 2, 3)])))
    return join(L)


def snow(Q, w, h, taper=True, sides=5):
    """a roll of snow along the line Q (points on the surface it lies on)"""
    Q = np.asarray(Q, float)
    n = len(Q)
    k = np.ones(n)
    if taper:
        k[0] = k[-1] = 0.62
    T = [(-1, -0.12), (-0.86, 0.62), (0, 1), (0.86, 0.62), (1, -0.12)] if sides == 5 else [(-1, -0.1), (-0.5, 0.95), (0.5, 0.95), (1, -0.1)]
    sec = np.array([[(x * w * u, y * h * (u if taper else 1)) for x, y in T] for u in k])
    K = np.array([[SNOW_A if y < 0 else SNOW for _, y in T]] * n)
    return sweep(Q, sec, K, caps=(SNOW * 0.95, SNOW * 0.95))


def post(x, z, y0, y1, r, c0, c1, cap, sides=6):
    """a round post that stands upright"""
    return sweep([(x, y0, z), (x, y1, z)], np.array([ring(sides, r), ring(sides, r)]), np.array([c0, c1], float), ref=(0, 0, 1), caps=(None, cap))


def ball(c, r, col, sides=7, st=(1.15, 0.62, 0.0, -0.62, -1.15), squash=0.86, cap=True):
    """a paper lantern: a soft ball with a flat top and foot"""
    c = np.asarray(c, float)
    P, K = [], []
    for i, e in enumerate(st):
        a = np.arange(sides + 1) / sides * 2 * math.pi
        P.append(np.stack([np.cos(a) * math.cos(e), np.full(sides + 1, math.sin(e) * squash), np.sin(a) * math.cos(e)], 1) * r + c)
        K.append(np.repeat((np.asarray(col) * (0.82 if i in (0, len(st) - 1) else 1.0))[None], sides + 1, 0))
    return grid(np.array(P), np.array(K), lambda X: X - c, close=True)


def lantern(B, top, col, r=0.34, cord=0.22, fine=True):
    """hangs from the point top"""
    x, y, z = top
    c = (x, y - cord - r * 0.86, z)
    B.add("M_ToyGlow", ball(c, r, col, 6 if fine else 5, (1.15, 0.62, 0.0, -0.62, -1.15) if fine else (1.1, 0.0, -1.1)))
    for yy, h in ((c[1] + r * 0.84, 0.09), (c[1] - r * 0.84, 0.09)):
        B.add("M_ToyShiny", sweep([(x, yy + h / 2, z), (x, yy - h / 2, z)], ring(5 if fine else 3, r * 0.46), GOLD * 0.9, ref=(0, 0, 1), caps=(GOLD, GOLD * 0.6)))
    if fine:
        B.add("M_ToyWood", beam((x, y + 0.06, z), (x, c[1] + r * 0.8, z), 0.05, 0.05, WOODD, up=(0, 0, 1), ends=False))


def curl(B, foot, d, h, col, fine=True):
    """a carved post that rolls up at its end like the stem of an old ship. d = the way it bows (along x)"""
    x, y, z = foot
    T = np.linspace(0, 1, 9 if fine else 5)
    Q, r = [], []
    for t in T:
        if t < 0.45:
            u = t / 0.45
            Q.append((x + d * 0.10 * u * u, y + (h - 0.42) * u, z))
        else:
            u = (t - 0.45) / 0.55
            a, q = -0.35 + u * 4.3, 0.34 * (1 - 0.62 * u)
            Q.append((x + d * (0.10 + 0.32 - q * math.cos(a) * 0.94), y + h - 0.42 + 0.10 + q * math.sin(a), z))
        r.append(0.125 * (1 - 0.55 * t))
    B.add("M_ToyShiny", sweep(Q, np.array([ring(4, a * 1.25, a * 1.25, 0.5) for a in r]), np.array([lerp(col, GOLD, 0.0 if t < 0.5 else 1.0) for t in T]), ref=(0, 0, 1), caps=(None, GOLD), flat=False))


# ---------------------------------------------------------------- the footbridge, 9 m over the boats
def bridge(L):
    S = Strip(366.0)
    X = 14.9
    top = lambda x: 10.02 + 0.85 * (1 - (x / X) ** 2)
    out = []
    for e, fine in (("", True), ("_far", False)):
        B = Bag()
        n = 14 if fine else 6
        xs = np.linspace(-X, X, n + 1)
        for a, b in zip(xs, xs[1:]):
            for sz in (-1, 1):                                                          # the two bearing arches
                B.add("M_ToyWood", beam((a, top(a) - 0.36, sz * 0.88), (b, top(b) - 0.36, sz * 0.88), 0.26, 0.50, WOOD2, drop="t", ends=False))
        m = 30 if fine else 6
        bx = np.linspace(-X, X, m + 1)
        for i, (a, b) in enumerate(zip(bx, bx[1:])):                                    # boards
            c = lerp(WOOD, WOOD2, (0.0, 0.55, 0.2, 0.8, 0.35)[i % 5]) if fine else lerp(WOOD, WOOD2, 0.4)
            B.add("M_ToyWood", beam((a, top(a) - 0.05, 0), (b, top(b) - 0.05, 0), 2.24, 0.12, c, ends=False))
        # struts down to the rock, with a tie between them
        for sx in (-1, 1):
            for sz in (-1, 1):
                B.add("M_ToyWood", beam((sx * 14.4, 5.45, sz * 0.70), (sx * 6.6, top(6.6) - 0.55, sz * 0.86), 0.30, 0.34, WOOD2 * 0.92))
                if fine:
                    B.add("M_ToyWood", beam((sx * 11.0, 7.85, sz * 0.76), (sx * 10.4, top(10.4) - 0.5, sz * 0.88), 0.20, 0.20, WOOD2, ends=False, up=(0, 0, 1)))
                B.add("M_ToyWood", beam((sx * 13.02, 5.0, sz * 0.72), (sx * 13.16, 9.45, sz * 0.72), 0.36, 0.40, WOOD2, up=(1, 0, 0)))
            B.add("M_ToyStone", slab((sx * 13.1, 5.12, 0), (0.95, 0.62, 2.5), hexl("#7F8FC8"), 0.10, light=hexl("#C9D3F4")))     # the sill the struts stand on
            B.add("M_ToySnow", snow([(sx * 12.86, 5.10, -1.1), (sx * 12.86, 5.10, 1.1)], 0.20, 0.13, sides=4))
            B.add("M_ToyWood", beam((sx * 10.9, 7.75, -0.95), (sx * 10.9, 7.75, 0.95), 0.22, 0.22, WOOD2))
        # railings: posts, crosses, a hand rail with snow on it
        p = np.linspace(-X + 0.5, X - 0.5, 13 if fine else 7)
        for sz in (-1, 1):
            z = sz * 1.02
            for i, x in enumerate(p):
                if 0 < i < len(p) - 1:
                    B.add("M_ToyWood", beam((x, top(x) - 0.55, z), (x, top(x) + 1.06, z), 0.13, 0.13, WOOD, drop="", up=(0, 0, 1), ends=False))
            for a, b in zip(p, p[1:]):
                B.add("M_ToyWood", beam((a, top(a) + 1.08, z), (b, top(b) + 1.08, z), 0.20, 0.11, WOOD * 1.03, ends=False))
                if fine and sz < 0:
                    B.add("M_ToyWood", beam((a, top(a) + 0.14, z), (b, top(b) + 0.98, z), 0.07, 0.09, WOOD2, ends=False), beam((a, top(a) + 0.98, z + 0.001 * sz), (b, top(b) + 0.14, z + 0.001 * sz), 0.055, 0.09, WOOD2, ends=False))
                else:
                    B.add("M_ToyWood", beam((a, top(a) + 0.55, z), (b, top(b) + 0.55, z), 0.07, 0.12, WOOD2, ends=False))
            q = np.linspace(-X + 0.9, X - 0.9, 11 if fine else 5)
            B.add("M_ToySnow", snow([(x, top(x) + 1.125, z) for x in q], 0.15, 0.17, sides=5 if fine else 4))
            q = np.linspace(-X + 0.3, X - 0.3, 9 if fine else 4)
            B.add("M_ToySnow", snow([(x, top(x) + 0.0, z * 0.90) for x in q], 0.20, 0.13, sides=4))
            for sx in (-1, 1):
                curl(B, (sx * (X - 0.5), top(X) - 0.5, z), sx, 2.75, PURPLE, fine)
        for x, c in ((-9.0, CORAL), (-4.6, GOLD), (0.0, PURPLE * 1.15), (4.6, GOLD), (9.0, CORAL)):
            lantern(B, (x, top(x) - 0.60, -0.90), c, 0.37, 0.12, fine)
        out.append(dict(name="Footbridge" + e, at=(S.x0, 0, S.z0), mesh=B.out(S)))
        P = np.concatenate([q[0] for _, q in out[-1]["mesh"]])
        a = np.abs(P[:, 0] + S.x0) < 1e9
        d = np.abs((P[:, 0]) * math.cos(0) - 0)
        print("lowest within 9.5 m of the middle", round(float(P[(d < 9.0) & a][:, 1].min()), 2))
    return out


# ---------------------------------------------------------------- the boathouse
def boathouse(L):
    S = Strip(62.0)
    sh = float(shore(62.0, 1))
    g = S.ground(L, -9, 12, 34)
    W, D, FL, EV, RI = 3.3, 8.2, 0.95, 3.75, 7.1                                        # half width, depth, floor, eaves, ridge
    x0 = sh + 1.3
    x1 = x0 + D
    out = []
    for e, fine in (("", True), ("_far", False)):
        B = Bag()
        roof = lambda z: RI - (RI - EV) * abs(z) / W
        # walls of upright boards in two reds
        def wall(pts, n, k):
            """a row of boards: pts(u) -> bottom and top at u in 0..1"""
            us = np.linspace(0, 1, k + 1)
            for i, (a, b) in enumerate(zip(us, us[1:])):
                (p0, p1), (q0, q1) = pts(a), pts(b)
                c = lerp(RED, RED2, (0.0, 0.45, 0.15, 0.6)[i % 4] if fine else 0.25)
                B.add("M_ToyWood", face(mesh([p0, q0, q1, p1], n, [c * 0.72, c * 0.72, c, c], [(0, 1, 2), (0, 2, 3)]), out=np.asarray(n, float)))
        for sz in (-1, 1):
            wall(lambda u: ((x0 + D * u, FL - 0.35, sz * W), (x0 + D * u, EV, sz * W)), (0, 0, sz), 9 if fine else 1)
        dw, dh = 1.75, 2.75                                                              # the gate towards the water
        for a, b in ((-W, -dw), (dw, W)):
            wall(lambda u: ((x0, FL - 0.35, a + (b - a) * u), (x0, roof(a + (b - a) * u), a + (b - a) * u)), (-1, 0, 0), 3 if fine else 1)
        for a, b in ((-dw, 0), (0, dw)):
            wall(lambda u: ((x0, FL + dh, a + (b - a) * u), (x0, roof(a + (b - a) * u), a + (b - a) * u)), (-1, 0, 0), 3 if fine else 1)
        for a, b in ((-W, 0), (0, W)):
            wall(lambda u: ((x1, FL - 0.35, a + (b - a) * u), (x1, roof(a + (b - a) * u), a + (b - a) * u)), (1, 0, 0), 1)
        # the dark inside, warm at the back
        ins, warm = hexl("#3A1C1E"), hexl("#B8622E")
        q = 3.4
        for P, n, K in (([(x0 + 0.02, FL, -dw), (x0 + q, FL, -dw), (x0 + q, FL + dh, -dw), (x0 + 0.02, FL + dh, -dw)], (0, 0, 1), (ins * 1.5, warm, warm * 0.7, ins)),
                        ([(x0 + 0.02, FL, dw), (x0 + q, FL, dw), (x0 + q, FL + dh, dw), (x0 + 0.02, FL + dh, dw)], (0, 0, -1), (ins * 1.5, warm, warm * 0.7, ins)),
                        ([(x0 + q, FL, -dw), (x0 + q, FL, dw), (x0 + q, FL + dh, dw), (x0 + q, FL + dh, -dw)], (-1, 0, 0), (warm, warm, warm * 0.8, warm * 0.8)),
                        ([(x0 + 0.02, FL + dh, -dw), (x0 + q, FL + dh, -dw), (x0 + q, FL + dh, dw), (x0 + 0.02, FL + dh, dw)], (0, -1, 0), (ins, warm * 0.5, warm * 0.5, ins)),
                        ([(x0 + 0.02, FL, -dw), (x0 + q, FL, -dw), (x0 + q, FL, dw), (x0 + 0.02, FL, dw)], (0, 1, 0), (WOOD2, WOOD2 * 0.9, WOOD2 * 0.9, WOOD2))):
            B.add("M_ToyWood", face(mesh(P, n, np.array(K), [(0, 1, 2), (0, 2, 3)]), out=np.asarray(n, float)))
        B.add("M_ToyWood", beam((x0 + 0.06, FL - 0.16, -dw - 0.05), (x0 + 0.06, FL - 0.16, dw + 0.05), 0.10, 0.29, WOOD2, ends=False))      # the sill of the gate: nobody looks through under the floor
        # cream frames: gate, corners, gable
        fx = x0 - 0.04
        for z in (-dw, dw):
            B.add("M_ToyShiny", beam((fx, FL - 0.05, z), (fx, FL + dh + 0.08, z), 0.22, 0.16, CREAM, up=(1, 0, 0), dark=0.8, ends=False))
        B.add("M_ToyShiny", beam((fx, FL + dh + 0.10, -dw - 0.22), (fx, FL + dh + 0.10, dw + 0.22), 0.18, 0.24, CREAM, dark=0.8))
        for z in (-W, W):
            B.add("M_ToyShiny", beam((fx + 0.02, FL - 0.35, z), (fx + 0.02, EV + 0.05, z), 0.20, 0.20, CREAM, up=(1, 0, 0), dark=0.8, ends=False))
            for sg in (0, 1):
                a, b = (x0 - 0.39, EV - 0.30, np.sign(z) * (W + 0.34)), (x0 - 0.39, RI + 0.05, 0.0)
            B.add("M_ToyShiny", beam(a, b, 0.14, 0.30, CREAM, up=(0, 1, 0), dark=0.85, ends=False))
        # roof: boards under thick snow
        ov, th = 0.46, 0.14
        for sz in (-1, 1):
            nrm = unit(np.array((0, W, sz * (RI - EV))))
            a, b = np.array((0, RI, 0.0)), np.array((0, EV - 0.34, sz * (W + 0.335)))
            for y, c, n in ((0.02, WOODD * 1.25, -nrm),):                                # what one sees from below
                B.add("M_ToyWood", face(mesh([a + (x0 - ov, y, 0), a + (x1 + ov, y, 0), b + (x1 + ov, y, 0), b + (x0 - ov, y, 0)], n, c, [(0, 1, 2), (0, 2, 3)]), out=n))
            k = 6 if fine else 3
            jit = 0.10 + (np.random.RandomState(4 + sz).uniform(0, 0.16, k) if fine else np.full(k, 0.08))
            U, V = np.linspace(0, 1, k), (0.0, 0.10, 0.55, 0.93, 1.0, 1.0) if fine else (0.0, 0.5, 1.0, 1.0)
            H = (0.40, 0.52, 0.46, 0.40, 0.16, 0.0) if fine else (0.42, 0.46, 0.30, 0.0)
            P = np.array([[lerp(a, b, v) + nrm * h + np.array((x0 - ov - 0.05 + (D + 2 * ov + 0.1) * u, 0, 0)) + (unit(b - a) * jit[j] if i >= len(V) - 2 else 0) for j, u in enumerate(U)] for i, (v, h) in enumerate(zip(V, H))])
            P[0, :, 2] = 0
            P[0, :, 1] = RI + 0.46
            K = np.array([[SNOW_A if i == len(V) - 1 else SNOW] * k for i in range(len(V))])
            dn = unit(b - a)
            NN = np.array([[unit(nrm + (0, 0.35, 0)) if i == 0 else unit(nrm * 0.75 + dn) if i == len(V) - 2 else unit(dn - nrm * 0.15) if i == len(V) - 1 else nrm] * k for i in range(len(V))])
            B.add("M_ToySnow", grid(P, K, nrm, N=NN))
            for i, n in ((0, (-1, 0, 0)), (-1, (1, 0, 0))):                              # its ends
                q_ = np.concatenate([P[:, i], [b + np.array((P[0, i, 0], -0.02, 0)), a + np.array((P[0, i, 0], -0.02, 0))]])
                B.add("M_ToySnow", face(mesh(q_, n, lerp(SNOW_A, SNOW, 0.55), [(len(q_) - 1, j, j + 1) for j in range(len(q_) - 2)]), out=np.asarray(n, float)))
        # a round window with light in the gable
        c = np.array((x0 - 0.02, FL + dh + 1.25, 0))
        a = (np.arange(8) + 0.5) / 8 * 2 * math.pi
        R8 = np.stack([np.zeros(8), np.sin(a), np.cos(a)], 1)
        B.add("M_ToyGlow", face(mesh(c + R8 * 0.40 + (-0.02, 0, 0), (-1, 0, 0), WARM, [(0, i, i + 1) for i in range(1, 7)]), out=np.array((-1.0, 0, 0))))
        B.add("M_ToyShiny", grid(np.array([np.concatenate([c + R8 * r + (-o, 0, 0), (c + R8 * r + (-o, 0, 0))[:1]]) for r, o in ((0.39, 0.03), (0.42, 0.12), (0.54, 0.12), (0.57, 0.0))]), CREAM, lambda X: (X - c) * 0.3 + (-1, 0, 0), close=True))
        # stone feet and floor edge
        for x in (x0 + 0.35, x0 + D / 2, x1 - 0.35):
            for z in (-W + 0.3, W - 0.3):
                y = float(g(x, z))
                B.add("M_ToyWood", slab((x, FL - 0.30, z), (0.62, FL - 0.30 - y + 0.5, 0.62), hexl("#7485C0"), 0.0, "b"))
        B.add("M_ToyWood", beam((x0 - 0.02, FL - 0.42, -W - 0.05), (x0 - 0.02, FL - 0.42, W + 0.05), 0.30, 0.34, WOOD2), beam((x0 + 0.06, FL - 0.42, -W), (x1 + 0.05, FL - 0.42, -W), 0.26, 0.34, WOOD2), beam((x0 + 0.06, FL - 0.42, W), (x1 + 0.05, FL - 0.42, W), 0.26, 0.34, WOOD2))
        # the slipway: rails and boards down into the water
        a, b = np.array((x0 - 0.1, FL - 0.10, 0.0)), np.array((sh - 3.4, -0.75, 0.0))
        for sz in (-1, 1):
            B.add("M_ToyWood", beam(a + (0, 0, sz * 1.15), b + (0, 0, sz * 1.15), 0.24, 0.26, WOOD2))
        k = 11 if fine else 1
        for i in range(k):
            t = (i + 0.5) / k
            p = lerp(a, b, t)
            q = unit(b - a) * (4.6 / k * 0.40 if fine else 4.6 / k * 0.5)
            B.add("M_ToyWood", beam(p - q + (0, 0.155, 0), p + q + (0, 0.155, 0), 2.7 if fine else 2.5, 0.09, lerp(WOOD, WOOD2, (0.1, 0.7, 0.35)[i % 3]), drop="" if fine else "u", ends=fine))
        # a boat's nose in the gate: the next race is coming
        if True:
            hull = []
            for x, w, y in ((x0 - 1.7, 0.02, 1.10), (x0 - 1.1, 0.24, 0.92), (x0 - 0.1, 0.46, 0.78), (x0 + 2.4, 0.62, 0.70)):
                hull.append([(x, FL + 0.55 + y, -w), (x, FL + 0.62 + y * 0.45, -w * 1.02), (x, FL + 0.42, -w * 0.45), (x, FL + 0.36, 0), (x, FL + 0.42, w * 0.45), (x, FL + 0.62 + y * 0.45, w * 1.02), (x, FL + 0.55 + y, w)])
            hull = np.array(hull)
            for j, back in enumerate((-0.10, 0.10, 0.34, 0.42, 0.34, 0.10, -0.10)):                  # (the stem leans forward)
                hull[0, j, 0] += back
            ax = np.array([(x, FL + 1.1, 0) for x in hull[:, 0, 0]])[:, None]
            B.add("M_ToyShiny", grid(hull, np.array([[GOLD, PURPLE, PURPLE * 0.8, GOLD, PURPLE * 0.8, PURPLE, GOLD]] * 4), lambda X: (X - ax) * (0, 0.3, 8)))
            for j in (0, 6) if fine else ():
                B.add("M_ToyShiny", tube(hull[:, j], 0.055, GOLD, 5, caps=(GOLD, None)))
            q = (hull[0, 2] + hull[0, 4]) / 2
            k = [hull[0, 3] + (0.10, 0.03, 0), q + (-0.02, 0, 0), (hull[0, 1] + hull[0, 5]) / 2 + (-0.02, 0, 0), (hull[0, 0] + hull[0, 6]) / 2 + (-0.03, 0.02, 0)]
            t = k[-1]
            k += [t + (-0.10, 0.26, 0), t + (-0.06, 0.50, 0), t + (0.12, 0.60, 0), t + (0.27, 0.50, 0), t + (0.25, 0.34, 0)]      # a golden stem that ends in a curl
            B.add("M_ToyShiny", tube(k if fine else k[::2], 0.075, GOLD, 6 if fine else 4, caps=(GOLD, GOLD)))
            for x in (x0 + 0.5, x0 + 2.0):
                B.add("M_ToyWood", beam((x, FL + 0.18, -0.75), (x, FL + 0.18, 0.75), 0.24, 0.40, WOOD2))
        for z in (-dw - 0.62, dw + 0.62):                                               # lanterns beside the gate
            B.add("M_ToyWood", beam((x0 + 0.05, FL + dh - 0.12, z), (x0 - 0.62, FL + dh - 0.12, z), 0.09, 0.09, WOODD))
            lantern(B, (x0 - 0.52, FL + dh - 0.15, z), GOLD if z < 0 else CORAL, 0.27, 0.10, fine)
        if fine:                                                                        # icicles under the gable's edge and a rack of paddles on the wall
            for i, (cw, cb) in enumerate(((PURPLE, GOLD), (CORAL, CREAM), (GREEN, GOLD))):
                x = x0 + 1.0 + i * 0.62
                z = -W - 0.12
                B.add("M_ToyWood", beam((x, FL + 0.95, z), (x, FL + 2.55, z), 0.055, 0.055, WOOD, up=(0, 0, 1), ends=False))
                B.add("M_ToyShiny", beam((x, FL + 0.35, z), (x, FL + 1.0, z), 0.27, 0.05, cw, up=(0, 0, 1)), beam((x, FL + 0.55, z), (x, FL + 0.68, z), 0.275, 0.056, cb, up=(0, 0, 1)), beam((x - 0.10, FL + 2.56, z), (x + 0.10, FL + 2.56, z), 0.06, 0.07, cw))
            for y in (1.35, 2.2):
                B.add("M_ToyWood", beam((x0 + 0.75, FL + y, -W - 0.035), (x0 + 2.5, FL + y, -W - 0.035), 0.10, 0.09, WOOD2))
        jetty(B, S, g, fine)
        out.append(dict(name="Boathouse" + e, at=(S.x0, 0, S.z0), mesh=B.out(S)))
    return out


def jetty(B, S, g, fine):
    """beside the house, on posts out over the water"""
    z0, w, y = 7.2, 1.15, 0.92
    a, b = float(shore(S.s + z0, 1)) + 2.2, 12.9
    k = 20 if fine else 3
    xs = np.linspace(a, b, k + 1)
    for i, (p, q) in enumerate(zip(xs, xs[1:])):
        B.add("M_ToyWood", beam((p, y - 0.05, z0), (q, y - 0.05, z0), 2 * w, 0.11, lerp(WOOD, WOOD2, (0.1, 0.65, 0.3, 0.8)[i % 4]), drop="" if fine else "u", ends=i == k - 1))
    for sz in (-1, 1):
        B.add("M_ToyWood", beam((a, y - 0.22, z0 + sz * (w - 0.18)), (b + 0.12, y - 0.22, z0 + sz * (w - 0.18)), 0.18, 0.24, WOOD2, drop="t"))
        px = np.linspace(a - 0.6, b + 0.25, 4)
        for i, x in enumerate(px):
            z, h = z0 + sz * (w + 0.13), 2.35 if i == 3 else 1.55
            B.add("M_ToyWood", post(x, z, -1.4, h, 0.15, WOOD2 * 0.5, WOOD, WOOD, 6 if fine else 4))
            B.add("M_ToySnow", snow([(x - 0.12, h - 0.01, z), (x + 0.12, h - 0.01, z)], 0.17, 0.17, sides=4))
            if i == 3:
                B.add("M_ToyWood", beam((x, h - 0.28, z), (x - 0.62, h - 0.28, z), 0.09, 0.09, WOODD))
                lantern(B, (x - 0.52, h - 0.30, z), CORAL if sz < 0 else GOLD, 0.25, 0.06, fine)
        if fine:                                                                        # a rope from post to post
            for p, q in zip(px, px[1:]):
                t = np.linspace(0, 1, 5)
                B.add("M_ToyWood", tube([(p + (q - p) * u, 1.32 - 0.34 * 4 * u * (1 - u) * 0.7, z0 + sz * (w + 0.13)) for u in t], 0.035, CREAM * 0.92, 4))
    for sz, u in ((1, (0.0, 0.34, 0.68, 0.95)), (-1, (0.08, 0.40, 0.74, 0.97))):       # snow swept to the edges
        B.add("M_ToySnow", snow([(lerp(a, b, t), y - 0.01, z0 + sz * (w - 0.20)) for t in u], 0.21, 0.17, sides=5 if fine else 4))
    if fine:                                                                            # a life ring on the outermost post
        c, n = np.array((b + 0.06, 1.42, z0 - w - 0.13)), 12
        A = np.arange(n + 1) / n * 2 * math.pi
        G = np.array([[c + np.array((-0.16, math.sin(t) * r, math.cos(t) * r)) + np.array((-h, 0, 0)) for t in A] for r, h in ((0.17, 0.0), (0.24, 0.09), (0.33, 0.09), (0.40, 0.0))])
        K = np.array([[CORAL if (j // 3) % 2 else CREAM for j in range(n + 1)]] * 4)
        B.add("M_ToyShiny", grid(G, K, lambda X: (X - c) * 0.4 + (-0.4, 0, 0), close=True))


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    L = Land(os.path.join(A[0], "land.glb"))
    for n in A[1:] or ["bridge", "boathouse"]:
        write_glb(os.path.join(A[0], n + ".glb"), globals()[n](L), MATS)
