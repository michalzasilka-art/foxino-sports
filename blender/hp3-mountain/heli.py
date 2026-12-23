"""The red and white rescue helicopter of the start (no words, no marks): blender -b --factory-startup -P heli.py -- <out folder>
Pivot: on top of the front skid, in its middle. +x = its nose, +z = the open door, where the four riders stand. Nodes: helicopter > Rotor (turns round its own y), TailRotor (its own z)."""
import math
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import mt_lib as M  # noqa: E402
from vol import hexl  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
RED, WHITE, GLASS, DARK, IN, SEAT, STEEL, TIP, PAD, SKY = (hexl(h) for h in ("#D92A24", "#F4F2EE", "#1B2A4A", "#23283A", "#39415C", "#F07A22", "#4A5068", "#F2B32E", "#A9B4CC", "#9CC4F4"))
CZ = -1.31                                                                             # the middle of the cabin: its side stays 0.37 m behind the skid they stand on


def paint(P, F, col, limit=35):
    """faces (triangles or quads) with one colour each -> mesh; edges between colours are sharp in colour, soft in shape"""
    T, K = [], []
    for f, c in zip(F, col):
        for k in range(1, len(f) - 1):
            T.append((f[0], f[k], f[k + 1])), K.append(c)
    T, K, P = np.array(T), np.array(K), np.asarray(P, np.float32)
    ok = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) > 1e-6
    T, K = T[ok], K[ok]
    V, N, I, _ = M.normals(P, T, limit)
    key, vv, nn, cc, J = {}, [], [], [], np.empty_like(I)
    for i, t in enumerate(I):
        for q, v in enumerate(t):
            k = (int(v), *np.round(K[i], 4))
            if k not in key:
                key[k] = len(vv)
                vv.append(V[v]), nn.append(N[v]), cc.append(K[i])
            J[i, q] = key[k]
    return [np.array(vv, np.float32), np.array(nn, np.float32), np.array(cc, np.float32), J]


def loft(S, m, colour, cz=CZ, skip=None, a0=0.0):
    """S: (x, bottom, top, half width, squareness)"""
    P, F, K = [], [], []
    for x, b, t, w, n in S:
        for j in range(m):
            a = a0 + 2 * math.pi * j / m
            c, s = math.cos(a), math.sin(a)
            P.append((x, (b + t) / 2 + (t - b) / 2 * math.copysign(abs(s) ** (2 / n), s), cz + w * math.copysign(abs(c) ** (2 / n), c)))
    P = np.array(P)
    for i in range(len(S) - 1):
        for j in range(m):
            f = (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j)
            c = P[list(f)].mean(0)
            if skip and skip(c):
                continue
            F.append(f), K.append(colour(c, a0 + 2 * math.pi * (j + 0.5) / m))
    F.append(tuple(range(m - 1, -1, -1))), K.append(colour(P[:m].mean(0), 0.0))
    F.append(tuple((len(S) - 1) * m + j for j in range(m))), K.append(colour(P[-m:].mean(0), 1.0))
    q = P[list(F[0])]
    if S[0][0] > S[-1][0]:                                                             # (from the nose back: the faces look out)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if n @ (q.mean(0) - np.array((q[:, 0].mean(), (S[0][1] + S[0][2]) / 2, cz))) < 0:
            F = [f[::-1] for f in F]
    return P, F, K


def box(x0, x1, y0, y1, z0, z1, c, inside=False, drop=()):
    P = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    F = dict(l=(0, 1, 3, 2), r=(4, 6, 7, 5), b=(0, 4, 5, 1), t=(2, 3, 7, 6), k=(0, 2, 6, 4), f=(1, 5, 7, 3))
    F = [f for n, f in F.items() if n not in drop]
    return np.array(P, float), [f[::-1] for f in F] if inside else F, [c] * len(F)


def tube(L, r, m, c, caps=True, ref=None):
    """round bar along the points L"""
    L = [np.array(q, float) for q in L]
    P, F = [], []
    for i, q in enumerate(L):
        t = (L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)])
        t /= np.linalg.norm(t)
        a = np.cross(t, ref or ((0, 0, 1.0) if abs(t[2]) < 0.8 else (1.0, 0, 0)))
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        P += [q + r * (a * math.cos(2 * math.pi * j / m) + b * math.sin(2 * math.pi * j / m)) for j in range(m)]
    for i in range(len(L) - 1):
        F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    if caps:
        F += [tuple(range(m - 1, -1, -1)), tuple((len(L) - 1) * m + j for j in range(m))]
    return np.array(P), F, [c] * len(F)


def many(parts, limit=35):
    return M.join([paint(*p, limit) for p in parts])


D0, D1, DB, DT = -1.02, 0.86, 0.60, 1.98                                              # the door opening


def skin(c, a):
    x, y, z = c
    if x > 1.50 and math.sin(a) > 0 and y < 2.02:
        return GLASS
    if 0.94 < x < 1.50 and 1.22 < y < 1.98 and abs(z - CZ) > 0.6:
        return GLASS
    if D0 < x < D1 and 1.22 < y < 1.98 and z < CZ - 0.6:
        return GLASS
    if -5.75 < x < -5.0:
        return WHITE
    return WHITE if math.sin(a) < -0.3 and x > -5 else RED


def build():
    n3 = 3.2
    hull = loft([(3.08, 1.00, 1.12, 0.06, 2), (2.98, 0.78, 1.34, 0.40, 2.3), (2.66, 0.58, 1.62, 0.66, 2.6), (2.12, 0.46, 1.92, 0.84, 2.9), (1.50, 0.41, 2.10, 0.92, n3), (0.94, 0.40, 2.16, 0.94, n3), (D1, 0.40, 2.16, 0.94, n3), (-0.08, 0.40, 2.17, 0.94, n3), (D0, 0.41, 2.17, 0.94, n3),
                 (-1.60, 0.48, 2.17, 0.91, n3), (-2.20, 0.74, 2.16, 0.78, 2.8), (-2.95, 1.16, 2.14, 0.52, 2.4), (-3.75, 1.45, 2.12, 0.32, 2.2), (-5.0, 1.68, 2.16, 0.22, 2), (-5.75, 1.80, 2.19, 0.18, 2), (-6.85, 1.96, 2.24, 0.09, 2)], 16, skin,
                skip=lambda c: D0 < c[0] < D1 and DB < c[1] < DT and c[2] > CZ + 0.6)
    room = box(D0 - 0.07, D1 + 0.07, DB - 0.05, DT + 0.005, CZ - 0.62, CZ + 0.80, IN, True, ("f",))
    # the cabin: three seats with headrests and harness, windows behind them, a sill, grab handles, a rope on the wall
    seats = []
    for x in (-0.72, -0.10, 0.52):
        seats += [box(x - 0.26, x + 0.26, DB - 0.02, 1.00, CZ - 0.58, CZ - 0.08, PAD, drop=("b", "k")), box(x - 0.25, x + 0.25, 1.00, 1.55, CZ - 0.60, CZ - 0.42, PAD, drop=("b", "k")), box(x - 0.15, x + 0.15, 1.54, 1.76, CZ - 0.58, CZ - 0.44, SEAT, drop=("k",))]
        seats += [box(x + e - 0.03, x + e + 0.03, 1.00, 1.55, CZ - 0.44, CZ - 0.40, SEAT, drop=("k", "b", "t")) for e in (-0.13, 0.13)]
    view = [box(x - 0.13, x + 0.13, 1.28, 1.86, CZ - 0.70, CZ - 0.608, SKY, drop=("k", "l", "r", "b", "t")) for x in (-0.41, 0.21, 0.79 - 0.03)]
    sill = [box(D0 - 0.02, D1 + 0.02, DB - 0.045, DB + 0.015, CZ + 0.78, CZ + 0.955, TIP, drop=("k",))]
    frame = [box(D0 - 0.055, D0 + 0.01, DB, DT, CZ + 0.80, CZ + 0.948, WHITE, drop=("k", "b", "t")), box(D1 - 0.01, D1 + 0.055, DB, DT, CZ + 0.80, CZ + 0.948, WHITE, drop=("k", "b", "t"))]
    grip = [tube([(x, 0.98, CZ + 0.74), (x, 1.62, CZ + 0.74)], 0.022, 5, TIP) for x in (D0 + 0.07, D1 - 0.07)]
    a8 = [2 * math.pi * k / 9 for k in range(10)]
    rope = [tube([(D0 - 0.01 + 0.012 * k, 1.42 + 0.17 * math.sin(a), CZ + 0.30 + 0.17 * math.cos(a)) for k, a in enumerate(a8)], 0.035, 4, SEAT, ref=(1.0, 0, 0))]
    # outside: rescue winch over the door, air intakes and slits on the engine, a bar down the windscreen, a white band on the door
    winch = [tube([(0.55, 2.10, CZ + 0.45), (0.55, 2.30, CZ + 0.80), (0.55, 2.33, CZ + 1.04)], 0.055, 6, WHITE), tube([(0.40, 2.31, CZ + 1.04), (0.70, 2.31, CZ + 1.04)], 0.115, 10, TIP), tube([(0.55, 2.22, CZ + 1.04), (0.55, 2.02, CZ + 1.04)], 0.014, 3, DARK, False), box(0.52, 0.58, 1.93, 2.03, CZ + 1.01, CZ + 1.07, STEEL)]
    air = [box(0.24, 0.66, 2.17, 2.42, *sorted((CZ + sd * 0.40, CZ + sd * 0.60)), DARK) for sd in (-1, 1)] + [box(x, x + 0.07, 2.18, 2.40, *sorted((CZ + sd * 0.40, CZ + sd * (0.575 + 0.02 * x))), DARK, drop=("k" if sd > 0 else "f",)) for sd in (-1, 1) for x in (-0.72, -0.56, -0.40)]
    bar = tube([(2.99, 1.33, CZ), (2.66, 1.635, CZ), (2.12, 1.935, CZ), (1.50, 2.115, CZ)], 0.032, 4, RED)
    band = box(-2.845, -1.115, 0.90, 1.05, CZ + 0.93, CZ + 0.958, WHITE, drop=("k",))
    aerial = [box(x, x + 0.14, 2.10, 2.42, CZ - 0.012, CZ + 0.012, DARK, drop=("b",)) for x in (-3.9, -4.7)]
    door = box(-2.86, -1.10, 0.62, 1.98, CZ + 0.900, CZ + 0.948, RED)
    pane = box(-2.62, -1.34, 1.24, 1.84, CZ + 0.93, CZ + 0.960, GLASS, drop=("k",))
    rail = box(-2.95, 0.90, 2.00, 2.05, CZ + 0.80, CZ + 0.93, DARK)
    cowl = loft([(1.12, 2.05, 2.12, 0.30, 2.2), (0.75, 2.00, 2.48, 0.50, 2.6), (0.0, 2.00, 2.66, 0.56, 2.8), (-1.0, 2.00, 2.62, 0.52, 2.8), (-1.9, 1.98, 2.42, 0.40, 2.6), (-2.7, 1.95, 2.18, 0.20, 2.2)], 10, lambda c, a: WHITE if c[1] > 2.52 else RED)
    pipe = [tube([(-0.95, 2.34, CZ + sd * 0.26), (-1.55, 2.42, CZ + sd * 0.46), (-1.98, 2.47, CZ + sd * 0.62)], 0.12, 8, DARK) for sd in (-1, 1)]
    fin = [box(0, 1, 0, 1, 0, 1, RED), box(0, 1, 0, 1, 0, 1, WHITE)]
    Q = [(-6.30, 1.95), (-6.95, 2.05), (-7.45, 3.30), (-7.05, 3.32)]
    P = np.array([(x, y, CZ + z) for x, y in Q for z in (-0.055, 0.055)])
    fin = (P, [(1, 3, 5, 7), (6, 4, 2, 0), (0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (6, 0, 1, 7)], [WHITE] * 6)
    fin2 = (np.array([(x, y, CZ + z) for x, y in [(-6.45, 2.0), (-6.95, 2.0), (-7.10, 1.35), (-6.85, 1.35)] for z in (-0.045, 0.045)]), [f[::-1] for f in fin[1]] if False else fin[1], [RED] * 6)
    stab = box(-5.75, -5.25, 1.96, 2.02, CZ - 0.92, CZ + 0.92, WHITE)
    ends = [box(-5.90, -5.20, 1.72, 2.34, CZ + sd * 0.92 - 0.03, CZ + sd * 0.92 + 0.03, RED) for sd in (-1, 1)]
    shiny = many([hull, room, *seats, *view, *sill, *frame, *grip, *rope, *winch, *air, bar, band, *aerial, door, pane, rail, cowl, *pipe, fin, fin2, stab, *ends])
    zb = 2 * CZ - 0.1                                                                  # the back skid stands opposite the front one
    legs = [tube([(x, -0.03, 0.1), (x, 0.20, -0.12), (x, 0.44, -0.62), (x, 0.44, 2 * CZ + 0.62), (x, 0.20, zb + 0.22), (x, -0.03, zb)], 0.05, 6, STEEL, False) for x in (-1.35, 1.30)]
    skids = [tube([(-2.60, -0.07, z), (2.45, -0.07, z), (2.75, 0.0, z), (3.00, 0.24, z)], 0.07, 8, STEEL) for z in (0.1, zb)]
    mast = tube([(0.1, 2.55, CZ), (0.1, 3.42, CZ)], 0.085, 8, STEEL)
    metal = many([*legs, *skids, mast])
    lamp = many([tube([(2.42, 0.50, CZ), (2.56, 0.44, CZ)], 0.13, 10, hexl("#FFE2A0")), box(-0.62, 0.44, DT - 0.035, DT - 0.005, CZ + 0.05, CZ + 0.17, hexl("#FFE9BC"), drop=("t",)), box(-7.36, -7.24, 3.30, 3.40, CZ - 0.05, CZ + 0.05, hexl("#FF5A48"), drop=("b",))])    # landing light, the light of the cabin, a red one on the tail

    def blades(n, r0, r1, chord, th, droop, axis, c, tip):
        out = []
        for k in range(n):
            xs = (r0, r0 + 0.45 * (r1 - r0), r0 + 0.90 * (r1 - r0), r1)
            P = np.array([(x, -droop * (x / r1) ** 2 + sy * th / 2 + (-0.10 * chord if sz > 0 else 0.10 * chord), sz * chord / 2) for x in xs for sy, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))])
            F, K = [], []
            for i in range(3):
                for j in range(4):
                    F.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j)), K.append(tip if i == 2 else c)
            F += [(3, 2, 1, 0), (12, 13, 14, 15)]
            K += [c, tip]
            a = 2 * math.pi * k / n + 0.35
            R = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
            P = P @ R.T
            if axis == "z":
                P = np.stack([P[:, 0], P[:, 2], P[:, 1]], 1)
                F = [f[::-1] for f in F]
            f = P[list(F[0])]
            mid = P.mean(0)
            if np.cross(f[1] - f[0], f[2] - f[0]) @ (f.mean(0) - mid) < 0:
                F = [q[::-1] for q in F]
            out.append((P, F, K))
        return out
    grips = [(P @ np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))).T, F, K) for a in (2 * math.pi * k / 4 + 0.35 for k in range(4)) for P, F, K in [box(0.16, 0.78, -0.055, 0.05, -0.10, 0.10, STEEL)]]      # what holds each blade
    links = [tube([(0.20 * math.cos(a), -0.40, 0.20 * math.sin(a)), (0.32 * math.cos(a), -0.04, 0.32 * math.sin(a))], 0.022, 4, TIP, False) for a in (2 * math.pi * k / 4 + 0.75 for k in range(4))]
    rotor = many([*grips, *links, tube([(0, -0.46, 0), (0, -0.38, 0)], 0.25, 10, DARK), *blades(4, 0.18, 5.0, 0.32, 0.05, 0.22, "y", DARK, TIP), tube([(0, -0.12, 0), (0, 0.10, 0)], 0.27, 10, STEEL), tube([(0, 0.09, 0), (0, 0.20, 0)], 0.14, 8, RED)])
    tail = many([*blades(4, 0.05, 0.72, 0.14, 0.035, 0.0, "z", DARK, TIP), tube([(0, 0, -0.16), (0, 0, 0.07)], 0.09, 8, STEEL)])
    V = np.concatenate([shiny[0], metal[0]])
    b = (np.abs(V[:, 0]) < 2.4) & (V[:, 1] > 0.5) & (V[:, 1] < 1.9)
    print("nearest to the riders over the skid: z", round(float(V[b][:, 2].max()), 3), "(may be -0.35)", "size", V.min(0).round(2), V.max(0).round(2), flush=True)
    M.write_glb(os.path.join(OUT, "helicopter.glb"), [dict(name="helicopter", mesh=[("M_ToyShiny", shiny), ("M_ToyMetal", metal), ("M_Glow", lamp)], children=[
        dict(name="Rotor", at=(0.1, 3.46, CZ), mesh=[("M_ToyMetal", rotor)]), dict(name="TailRotor", at=(-7.18, 2.98, CZ + 0.20), mesh=[("M_ToyMetal", tail)])])], {"M_ToyShiny": {}, "M_ToyMetal": {}, "M_Glow": {}})


build()
