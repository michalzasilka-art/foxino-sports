"""THE PICTURE that decides the summit of the Halfpipe: the 45 degree face with the avalanche breaking loose, from the low game camera
(1.6 m high, 4.5 m behind him, 65 degrees upright, 390 x 844).
    blender -b --factory-startup -P face.py -- <out folder> [rocks near slabs low far scene ...]
writes *.bin and scene.json for draw.cjs. The rider comes from rider.py."""
import json
import math
import os
import sys
import time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from mesh_io import write_bin  # noqa: E402
from vol import Grid, noise, sst, smax, smin, hexl  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
OUT, JOBS = args[0], args[1:] or ["rocks", "near", "slabs", "low", "far", "scene"]
R2 = math.sqrt(0.5)
SUN = np.array((0.86, 0.34, 0.38))
SUN = SUN / np.linalg.norm(SUN)
T0 = time.time()
IDX = os.path.join(OUT, "meshes.json")
MESH = json.load(open(IDX)) if os.path.exists(IDX) else {}      # name -> its line in scene.json


def log(*a):
    print("[%5.1f]" % (time.time() - T0), *a, flush=True)


# ------------------------------------------------------------------ the face: s = metres down the fall line, u = to the left (+), h = out of the snow
def SLOPE(s):
    return 45 - 9 * sst(36, 90, s) - 7 * sst(90, 210, s)


_s = np.arange(-60, 420, 0.5)
_a = np.radians(SLOPE(_s))
_z = np.concatenate([[0], np.cumsum(np.cos(_a[:-1]) * 0.5)])
_y = -np.concatenate([[0], np.cumsum(np.sin(_a[:-1]) * 0.5)])
_i0 = int(60 / 0.5)
_z, _y = _z - _z[_i0], _y - _y[_i0]
UP, DOWN, LEFT = np.array((0, R2, R2)), np.array((0, -R2, R2)), np.array((1.0, 0, 0))
AXES = np.array([[1, 0, 0], [0, -R2, R2], [0, R2, R2]], np.float32)          # rows: u, s, h in the world (where the face is straight)


def world(u, s, h):
    a = np.radians(SLOPE(s))
    return np.stack(np.broadcast_arrays(u, np.interp(s, _s, _y) + h * np.cos(a), np.interp(s, _s, _z) + h * np.sin(a)), -1).astype(np.float32)


def local(P):
    """world -> u, s, h (exact on the straight part, close enough below)"""
    s = np.interp((P[..., 2] - P[..., 1]) * R2, (_z - _y) * R2, _s)
    y, z, a = np.interp(s, _s, _y), np.interp(s, _s, _z), np.radians(SLOPE(s))
    return P[..., 0], s, (P[..., 1] - y) * np.cos(a) + (P[..., 2] - z) * np.sin(a)


def TRACK(s):
    """his line: he came from the right and leans into a right turn"""
    return -0.050 * s * s * (s < 0)


# where the slab breaks (s, u): the line comes down beside him, jagged, and runs away ahead of him
FL = np.array([(-9, 1.9), (-6.5, 1.35), (-4.6, 1.75), (-3.1, 1.0), (-1.7, 1.28), (-0.5, 0.74), (0.7, 1.12), (1.7, 0.80), (3.0, 1.42), (4.3, 1.12), (5.6, 2.05), (7.4, 1.75), (9.2, 2.9), (11.5, 2.7), (13.5, 4.2), (17, 5.4), (22, 6.5)], np.float32)
# the cracks that shoot across in front of him: (s, u, half width)
CR = [[(1.7, 0.80, 0.150), (2.55, 0.34, 0.135), (2.35, -0.10, 0.120), (3.35, -0.62, 0.100), (3.15, -1.15, 0.080), (4.3, -1.75, 0.055), (4.7, -2.5, 0.03)],
      [(3.35, -0.62, 0.07), (4.6, -0.30, 0.055), (5.3, -0.72, 0.045), (6.9, -0.40, 0.03), (8.0, -0.9, 0.015)],
      [(4.3, 1.12, 0.10), (5.4, 0.55, 0.085), (6.5, 0.72, 0.065), (7.5, 0.10, 0.045), (9.2, 0.0, 0.02)],
      [(-0.5, 0.74, 0.07), (-1.35, 0.42, 0.05), (-1.9, 0.55, 0.035), (-2.9, 0.18, 0.015)]]


def seg(u, s, a, b):
    """distance to a piece of line and how far along it"""
    ds, du = b[0] - a[0], b[1] - a[1]
    t = np.clip(((s - a[0]) * ds + (u - a[1]) * du) / (ds * ds + du * du), 0, 1)
    return np.hypot(s - a[0] - t * ds, u - a[1] - t * du), t


def fracture(u, s):
    """signed distance to the fracture line: + on the broken side"""
    d = np.full(np.broadcast(u, s).shape, 1e9, np.float32)
    for a, b in zip(FL[:-1], FL[1:]):
        d = np.minimum(d, seg(u, s, a, b)[0])
    return np.where(u > np.interp(s, FL[:, 0], FL[:, 1]), d, -d)


def cracks(u, s):
    """distance to the edge of the open cracks (< 0 = in the crack)"""
    d = np.full(np.broadcast(u, s).shape, 1e9, np.float32)
    for c in CR:
        for a, b in zip(c[:-1], c[1:]):
            q, t = seg(u, s, a, b)
            d = np.minimum(d, q - (a[2] + (b[2] - a[2]) * t))
    return d + 0.018 * noise(u * 4.0, s * 4.0, seed=3) + 0.010 * noise(u * 9, s * 9, seed=4)


def snow(u, s, fine=True):
    """the wind's work: how high the snow lies over the plane of the face"""
    u, s = np.asarray(u, np.float32), np.asarray(s, np.float32)
    far = sst(20, 45, s)
    h = 0.20 * noise(u / 3.6, s / 5.5, seed=1) + far * 1.1 * noise(u / 15, s / 24, seed=2) + 0.10 * noise(u / 1.7, s / 2.6, seed=8)
    a, b = u * 0.82 + s * 0.57, -u * 0.57 + s * 0.82                         # ridges the wind has cut: long, slanting, steep on one side
    a = a + 0.55 * noise(u / 2.2, s / 2.2, seed=5)
    for lam, L, amp, sd in ((1.55, 5.2, 0.115, 21), (0.72, 2.6, 0.050, 22)):
        q = a / lam + 0.9 * noise(a / lam / 3, b / L, seed=sd)
        t = q - np.floor(q)
        saw = np.where(t < 0.72, sst(0, 0.72, t), 1 - sst(0.72, 1.0, t))
        h = h + amp * saw * sst(-0.25, 0.45, noise(a / lam / 1.7, b / L, seed=sd + 5)) * (1 + 1.2 * far)
    walls = 1 - sst(24, 60, s)                                               # the sides bank up to the rocks
    h = h + walls * (0.30 * np.maximum(0, -u - 1.9 - 0.10 * np.maximum(0, s - 4)) ** 1.25 + 0.20 * np.maximum(0, u - 3.4 - 0.12 * np.maximum(0, s - 6)) ** 1.2)
    h = h + far * 0.10 * np.maximum(0, np.abs(u) - 0.16 * s) ** 1.15
    if fine:                                                                 # his track: a deep groove with a thrown-up edge
        d = u - TRACK(s) - 0.02 * noise(s * 1.4, 3.3)
        h = h + sst(0.45, 0.0, s) * (-0.135 * sst(0.27, 0.10, np.abs(d)) + 0.085 * np.exp(-((d - 0.34) / 0.10) ** 2) * (1 + 0.5 * noise(s * 3.1, 1.0)) + 0.035 * np.exp(-((d + 0.33) / 0.09) ** 2))
    return h


SLAB = 0.50                                                                  # how thick the slab is that breaks


def near_sdf(u, s, h):
    H, f, c = snow(u, s), fracture(u, s), cracks(u, s)
    f = f + 0.05 * noise(u * 3.3, s * 3.3, seed=12) + 0.025 * noise(u * 8, s * 8, h * 3, seed=13)
    rough = 0.05 * noise(u * 2.6, s * 2.6, seed=14) + 0.03 * noise(u * 6, s * 6, seed=15)
    slab = smax(smax((h - H) * 0.86, f - 0.02, 0.10), -(c + 0.14 * np.maximum(0, H - h - 0.05)), 0.07)    # under the snow's top, this side of the break, not in a crack
    bed = h - (H - SLAB - 0.10 * sst(0, 3, f) + rough)                       # the hard old snow it slides on
    return smin(slab, bed, 0.05)


ROCKS = {}


def ao(P, N, solids, reach):
    """how open a point is to the sky: 0 .. 1, from the volumes themselves"""
    o = np.zeros(len(P), np.float32)
    for r, w in zip(reach, (0.30, 0.28, 0.24, 0.18)):
        q, d = P + N * r, np.full(len(P), 1e9, np.float32)
        for f in solids:
            d = np.minimum(d, f(q))
        o += w * np.clip(1 - d / r, 0, 1)
    return np.clip(1 - o, 0, 1)


def snow_solid(P):
    u, s, h = local(P)
    return (h - snow(u, s, False)) * 0.86


def rock_solids():
    return [g.at for g in ROCKS.values()]


SNOW, SNOW_AO, BLUE = hexl("#F7F3F0"), hexl("#A9A6DA"), hexl("#7F86CF")


def put(name, P, N, C, I, kind, group=None, **k):
    write_bin(os.path.join(OUT, name + ".bin"), P, N, C, I)
    MESH[name] = dict(file=name + ".bin", kind=kind, group=group or name, tris=len(I) // 3, **k)
    json.dump(MESH, open(IDX, "w"))
    log(name, "tris", len(I) // 3, "box", P.min(0).round(1), P.max(0).round(1))


def lerp(a, b, t):
    return a + (b - a) * np.asarray(t)[:, None]


def snow_colour(P, N, A):
    v = 0.5 + 0.5 * noise(P[:, 0] * 0.35, P[:, 1] * 0.35, P[:, 2] * 0.35, seed=30)
    return lerp(SNOW_AO, SNOW, np.clip(A, 0, 1) ** 0.8) * (0.955 + 0.045 * v)[:, None]


# ------------------------------------------------------------------ 1 the snow he rides on, with the break and the cracks
NU, NS = (-5.2, 6.4), (-7.0, 17.0)


def near():
    g = Grid((NU[0], NS[0], -1.05), (NU[1], NS[1], 1.75), 0.058)             # a grid in (u, s, h), turned into the world afterwards
    g.fill(near_sdf).blur(1)
    edge = 0.10
    out = lambda P: (P[:, 0] <= NU[0] + edge) | (P[:, 0] >= NU[1] - edge) | (P[:, 1] <= NS[0] + edge) | (P[:, 1] >= NS[1] - edge) | (P[:, 2] < -0.98)
    P, N, I = g.mesh(26000, drop=out)
    log("near volume", list(g.n))
    f, top = fracture(P[:, 0], P[:, 1]), snow(P[:, 0], P[:, 1])
    W, M = world(P[:, 0], P[:, 1], P[:, 2]), N @ AXES
    A = ao(P, N, [g.at], (0.08, 0.22, 0.5, 1.0))
    A2 = ao(W, M, rock_solids(), (0.3, 0.8, 2.0, 4.5)) if ROCKS else 1
    C = snow_colour(W, M, A * (0.35 + 0.65 * A2))
    deep = np.clip((top - P[:, 2] - 0.05) / 0.45, 0, 1)                      # in the break: layers of blue, darker towards the bottom
    lay = 0.5 + 0.5 * np.sin((P[:, 2] - top) * 34 + noise(P[:, 0], P[:, 1]) * 2)
    C = lerp(C, lerp(BLUE, SNOW_AO, 0.25 + 0.45 * lay * (1 - deep)) * 0.92, 0.78 * sst(0.02, 0.35, deep))
    C = lerp(C, SNOW_AO, 0.35 * sst(0.24, 0.08, np.abs(P[:, 0] - TRACK(P[:, 1]))) * (P[:, 1] < 0.3) * (f < 0))    # the groove: pressed snow, bluer
    put("near", W, M, C, I[::-1], "snow", "snow")                              # (u, s, h is a left-handed frame: turn the faces round)


# ------------------------------------------------------------------ 2 rock: tall wedges side by side, worn round, split by ledges
def tower(X, Y, Z, parts, seed, ledge=0.16):
    """parts: (x, z, radius, top y, taper degrees, lean x, lean z, sides, turn)"""
    wx, wz = 0.30 * noise(X / 2.4, Y / 3.2, Z / 2.4, seed), 0.30 * noise(X / 2.4, Y / 3.2, Z / 2.4, seed + 5)
    X, Z = X + wx, Z + wz
    D, rs = None, np.random.RandomState(seed)
    t = Y / 1.55 + 0.35 * noise(X / 3.5, Z / 3.5, seed=seed + 2)             # true level beds of stone: they show how steep the snow is
    t = t - np.floor(t)
    for x, z, r, top, tap, lx, lz, n, turn in parts:
        dy = top - Y
        cx, cz, d = x - lx * dy, z - lz * dy, None
        for i in range(n):
            a = math.radians(turn) + 2 * math.pi * i / n + rs.uniform(-0.22, 0.22)
            b = math.tan(math.radians(tap * rs.uniform(0.6, 1.5)))
            q = ((X - cx) * math.cos(a) + (Z - cz) * math.sin(a) - r * rs.uniform(0.82, 1.12) - b * dy) * math.cos(math.radians(tap))
            d = q if d is None else smax(d, q, 0.10)
        a, k = rs.uniform(0, 6.28), rs.uniform(0.8, 1.7)                   # the top is cut slanting: a wedge, not a table
        d = smax(d, (Y - top + k * ((X - cx) * math.cos(a) + (Z - cz) * math.sin(a)) + 0.55 * r * k) / math.hypot(1, k), 0.16)
        D = d if D is None else np.minimum(D, d)
    return D + 0.9 * ledge * (sst(0.0, 0.82, t) - sst(0.86, 1.0, t)) + 0.035 * noise(X * 1.3, Y * 0.8, Z * 1.3, seed + 7)


def ground_y(x, z):
    """the height of the snow under a place in the world"""
    s = np.interp(z, _z, _s)
    return float(np.interp(z, _z, _y) + snow(np.float32(x), np.float32(s), False) * 1.3)


def U_S(u, s):
    p = world(np.float32(u), np.float32(s), np.float32(0))
    return float(p[0]), float(p[1]), float(p[2])


# name: parts as (u, s, radius, height over the snow, taper, lean x, lean z, sides, turn), voxel, triangles, seed
TOWERS = {
    "rock_r1": ([(-3.15, 5.4, 0.75, 3.1, 7, 0.02, -0.04, 5, 20), (-3.6, 7.4, 1.05, 7.0, 6, -0.03, -0.03, 6, 50), (-4.3, 8.9, 1.2, 10.2, 5, -0.02, -0.05, 5, 10), (-3.75, 10.2, 0.95, 7.6, 6, 0.03, 0.02, 5, 80),
                 (-5.6, 7.4, 1.6, 12.5, 5, 0.0, 0.0, 6, 35), (-4.2, 11.9, 0.9, 4.6, 8, 0.02, 0.05, 5, 0), (-6.3, 10.8, 1.6, 13.0, 5, 0.0, 0.0, 5, 15)], 0.10, 5200, 3),
    "rock_r2": ([(-6.0, 17.2, 1.1, 5.2, 8, 0.02, 0.0, 5, 30), (-6.9, 19.3, 1.6, 9.5, 7, 0.0, -0.05, 6, 0), (-8.2, 21.5, 1.9, 12.0, 6, 0.0, -0.03, 5, 50), (-6.7, 23.0, 1.2, 5.5, 9, 0.03, 0.04, 5, 10), (-9.8, 18.5, 2.2, 11.0, 6, 0.0, 0.0, 6, 20)], 0.15, 3000, 9),
    "rock_l1": ([(5.4, 16.4, 0.9, 4.2, 8, -0.03, -0.05, 5, 10), (6.1, 18.6, 1.4, 9.0, 6, 0.02, -0.06, 6, 40), (7.3, 20.4, 1.6, 13.4, 5, 0.03, -0.04, 5, 0), (6.5, 22.4, 1.3, 8.2, 7, -0.02, 0.03, 5, 60), (9.0, 18.4, 2.0, 11.5, 6, 0.0, 0.0, 6, 25), (7.6, 24.6, 1.3, 5.0, 9, -0.03, 0.06, 5, 30)], 0.14, 4200, 5),
    "rock_r3": ([(-11.0, 36, 2.2, 9.0, 8, 0.0, 0.0, 5, 0), (-13.5, 40, 2.9, 15.0, 7, 0.0, -0.04, 6, 40), (-11.8, 45, 2.1, 8.0, 9, 0.02, 0.04, 5, 20), (-17.0, 38, 3.4, 17.0, 6, 0.0, 0.0, 5, 10)], 0.27, 1800, 14),
    "rock_l2": ([(12.0, 40, 2.4, 10.0, 8, 0.0, 0.0, 5, 0), (14.5, 44, 3.0, 17.0, 6, 0.0, -0.04, 6, 30), (12.5, 49, 2.2, 8.0, 9, -0.02, 0.04, 5, 50)], 0.27, 1800, 18),
    "rock_m1": ([(-3.2, 78, 2.6, 6.0, 10, 0.0, 0.0, 5, 0), (-6.2, 82, 3.4, 13.0, 8, 0.0, -0.03, 6, 30), (-9.5, 85, 2.8, 8.0, 10, 0.0, 0.04, 5, 60)], 0.30, 1300, 23),
    "rock_r4": ([(-22, 66, 4.0, 14, 8, 0, 0, 5, 0), (-27, 74, 5.0, 24, 7, 0, -0.03, 6, 20), (-23, 84, 3.6, 12, 9, 0, 0.03, 5, 40)], 0.45, 1300, 31),
    "rock_l3": ([(21, 76, 4.2, 15, 8, 0, 0, 5, 0), (26, 84, 5.2, 25, 7, 0, -0.03, 6, 50), (20, 96, 3.6, 11, 9, 0, 0.03, 5, 20)], 0.45, 1300, 37),
    "rock_m2": ([(7.5, 128, 4.0, 11, 9, 0, 0, 5, 0), (12, 134, 5.0, 20, 8, 0, 0, 6, 30), (17, 140, 4.0, 12, 10, 0, 0, 5, 10)], 0.48, 1000, 41),
}
ROCK, ROCK_D, ROCK_W, ROCK_L = hexl("#6E5F72"), hexl("#3F3858"), hexl("#8A6E68"), hexl("#A08A88")


def rocks(build=True):
    for name, (parts, vox, budget, seed) in TOWERS.items():
        pw, lo, hi = [], np.full(3, 1e9), np.full(3, -1e9)
        for u, s, r, top, tap, lx, lz, n, turn in parts:
            x, _, z = U_S(u, s)
            y = ground_y(x, z)
            pw.append((x, z, r, y + top, tap, lx, lz, n, turn))
            R = r + math.tan(math.radians(tap * 1.5)) * (top + 1) + 0.6
            lo, hi = np.minimum(lo, (x - R, y - R - 1.2, z - R)), np.maximum(hi, (x + R, y + top + 1.3, z + R))
        cache = os.path.join(OUT, name + ".npy")
        g = Grid(lo, hi, vox)
        if build:
            g.fill(lambda X, Y, Z: tower(X, Y, Z, pw, seed)).blur(2)
            np.save(cache, g.D)
        else:
            g.D = np.load(cache)
        ROCKS[name] = g
    log("rock volumes", {k: [int(q) for q in g.n] for k, g in ROCKS.items()})
    if not build:
        return
    for name, g in ROCKS.items():
        vox, budget = TOWERS[name][1:3]
        big = max(1.0, vox / 0.12)
        P, N, I = g.mesh(budget, drop=lambda P: snow_solid(P) < -0.25 * big)
        A = ao(P, N, rock_solids() + [snow_solid], tuple(r * big for r in (0.2, 0.6, 1.5, 3.5)))
        band = 0.5 + 0.5 * np.sin(P[:, 1] * 2 * math.pi / 1.55 + 2.0 * noise(P[:, 0] / 4, P[:, 2] / 4))
        c = lerp(lerp(ROCK, ROCK_W, 0.55 * band), ROCK_L, 0.55 * sst(0.35, 0.85, N[:, 1]))    # worn edges and tops are lighter
        c = lerp(ROCK_D, c, A ** 1.1) * (1.0 + 0.1 * noise(P[:, 0] / 1.3, P[:, 1] / 0.5, P[:, 2] / 1.3, 4))[:, None]
        put(name, P, N, c, I, "rock", "rocks")
        # snow on every ledge: the same rock pushed up a little and thinned, so only flat places carry it
        k = max(2, int(round(0.42 * big ** 0.6 / vox)))
        S = Grid(g.lo, g.lo + (g.n - 1) * vox, vox)
        S.n, S.D = g.n.copy(), np.full_like(g.D, 9.0)
        S.D[:, k:, :] = g.D[:, :-k, :] + 0.60 * k * vox
        S.blur(1)
        P, N, I = S.mesh(int(budget * 0.55), drop=lambda P: (g.at(P) < -0.02 * big) | (snow_solid(P) < -0.3 * big))
        if len(I):
            A = ao(P, N, [g.at, snow_solid], tuple(r * big for r in (0.15, 0.5, 1.2, 3.0)))
            put(name + "_snow", P, N, snow_colour(P, N, A), I, "snow", "snow on rocks")


# ------------------------------------------------------------------ 3 the slab in pieces: plates that tip and slide, blocks that tumble
def rot(ax, a):
    c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], np.float32)


def slabs():
    rs = np.random.RandomState(8)
    pts, s = [], -5.5
    while s < 15.5:
        f, sz = np.interp(s, FL[:, 0], FL[:, 1]), 1.05 + 0.05 * max(0, s)
        for j in range(4):
            pts.append((f + 0.55 * sz + j * 1.0 * sz + rs.uniform(-0.28, 0.28), s + rs.uniform(-0.34, 0.34) + 0.4 * (j % 2), j))
        s += 1.05 + 0.03 * max(0, s)
    pts = np.array(pts, np.float32)
    PP, NN, CC, II, k = [], [], [], [], 0

    def add(P, N, C, I):
        nonlocal k
        PP.append(P), NN.append(N), CC.append(C), II.append(I + k)
        k += len(P)
    for i, (pu, ps, j) in enumerate(pts):
        by = [q for m, q in enumerate(pts) if m != i and math.hypot(q[0] - pu, q[1] - ps) < 3.2]
        dist = math.hypot(pu, ps + 4.5)
        g = Grid((pu - 1.2, ps - 1.2, -0.85), (pu + 1.2, ps + 1.2, 0.85), 0.045 if dist < 9 else 0.07)

        def f(u, s, h):
            H = snow(u, s, False)
            d = (h - H) * 0.9
            for q in by:
                nx, ny = q[0] - pu, q[1] - ps
                L = math.hypot(nx, ny)
                d = smax(d, (u - (pu + q[0]) / 2) * nx / L + (s - (ps + q[1]) / 2) * ny / L + 0.035, 0.05)
            d = smax(d, np.hypot(u - pu, s - ps) - 1.05, 0.05)
            d = smax(d, -fracture(u, s) + 0.04, 0.05)
            d = smax(d, H - SLAB * 0.94 - h, 0.05)
            return d + 0.03 * noise(u * 3.1, s * 3.1, h * 3.1, seed=40) + 0.014 * noise(u * 8, s * 8, h * 8, seed=41)
        P, N, I = g.fill(f).blur(1).mesh(300 if dist < 8 else 190 if dist < 12 else 110)
        if len(I) < 60:
            continue
        dp = np.clip((snow(P[:, 0], P[:, 1], False) - P[:, 2]) / SLAB, 0, 1)
        A = ao(P, N, [g.at], (0.08, 0.2, 0.4, 0.8))
        side = sst(0.25, 0.8, 1 - np.clip(N[:, 2], 0, 1))
        lay = 0.5 + 0.5 * np.sin(P[:, 2] * 30 + i)
        C = lerp(snow_colour(P, N, A * 0.5 + 0.5), lerp(SNOW_AO, BLUE, 0.35 + 0.45 * lay), (0.62 + 0.25 * dp) * side)
        c0 = np.array((pu, ps, float(snow(np.float32(pu), np.float32(ps), False)) - 0.2), np.float32)
        a = min(1.0, 0.16 + 0.27 * j + 0.16 * max(0, 1 - abs(ps - 2.5) / 6))    # the farther from the line, the wilder
        Q = rot("x", math.radians(rs.uniform(9, 26) * a * 1.5)) @ rot("y", math.radians(rs.uniform(-20, 20) * a)) @ rot("z", math.radians(rs.uniform(-22, 22) * a))
        Q = Q.T if (Q @ np.array((0, -1, 0)))[2] < 0 else Q                  # (the edge that looks up the slope lifts, so the thickness shows)
        mv = np.array((0.10 + 0.40 * a * rs.uniform(0.5, 1.4), 0.12 + 0.9 * a * rs.uniform(0.4, 1.3), -0.10 + 0.16 * a * rs.uniform(-0.3, 1.6)), np.float32)
        P = (P - c0) @ Q.T + c0 + mv
        add(world(P[:, 0], P[:, 1], P[:, 2]), N @ Q.T @ AXES, C, I[::-1])
    log("plates", len(PP))
    proto = []                                                               # blocks: broken corners of the slab, thrown up and rolling
    for m in range(6):
        pl = [(v / np.linalg.norm(v), rs.uniform(0.30, 0.52)) for v in rs.normal(size=(7, 3))] + [((0, 0, 1), 0.27), ((0, 0, -1), 0.27)]

        def f(x, y, z):
            d = None
            for n, r in pl:
                q = x * n[0] + y * n[1] + z * n[2] - r
                d = q if d is None else smax(d, q, 0.045)
            return d + 0.028 * noise(x * 4, y * 4, z * 4, seed=60 + m)
        g = Grid((-0.8,) * 3, (0.8,) * 3, 0.05).fill(f).blur(1)
        proto.append([g.mesh(q) for q in (190, 80)])
    BL = []                                                                  # u, s, h, size
    for _ in range(74):
        s, q = rs.uniform(-3.6, 13), rs.uniform(0, 1)
        BL.append((np.interp(s, FL[:, 0], FL[:, 1]) + 0.25 + 3.0 * q ** 1.3, s, 0.15 + rs.uniform(0, 1) ** 1.6 * (0.9 + 1.9 * q), rs.uniform(0.16, 0.62) * (0.8 + 0.5 * q)))
    BL += [(0.62, 1.9, 0.32, 0.24), (0.42, 3.1, 0.55, 0.20), (0.78, 0.9, 0.46, 0.17), (0.20, 4.2, 0.35, 0.22), (-0.35, 3.6, 0.30, 0.13), (-0.9, 4.1, 0.28, 0.16), (0.95, 2.6, 1.05, 0.30), (1.05, 4.9, 1.5, 0.42), (1.35, 3.4, 1.9, 0.34)]
    BL += [(rs.uniform(-1.6, 1.0), rs.uniform(1.5, 9), 0.05 + 0.25 * rs.uniform(0, 1), rs.uniform(0.05, 0.13)) for _ in range(46)]
    for u, s, h, z in BL:
        P, N, I = proto[rs.randint(6)][0 if z * 10 / math.hypot(u, s + 4.5) > 0.35 else 1]
        Q = rot("x", rs.uniform(0, 6.28)) @ rot("y", rs.uniform(0, 6.28)) @ rot("z", rs.uniform(0, 6.28))
        w = world(np.float32(u), np.float32(s), snow(np.float32(u), np.float32(s), False) + h)
        add(P @ Q.T * z + w, N @ Q.T, lerp(np.broadcast_to(SNOW_AO, P.shape), SNOW, 0.72 + 0.28 * noise(P[:, 0] * 3, P[:, 1] * 3, P[:, 2] * 3, 9)), I)
    put("slabs", np.concatenate(PP), np.concatenate(NN), np.concatenate(CC), np.concatenate(II), "snow", "avalanche pieces")


# ------------------------------------------------------------------ 4 the face below him, down to the edge of the gorge
def grid_mesh(P):
    """a sheet of points (a, b, 3) -> points, normals and triangles"""
    a, b = P.shape[:2]
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    N = np.where(N[..., 1:2] < 0, -N, N)
    i = np.arange(a * b).reshape(a, b)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    p = P.reshape(-1, 3)
    n = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]])
    bad = np.einsum("ij,ij->i", n, N.reshape(-1, 3)[T[:, 0]]) < 0
    T[bad] = T[bad][:, ::-1]
    return p.astype(np.float32), N.reshape(-1, 3).astype(np.float32), T


def low():
    s = np.concatenate([np.arange(16.8, 40, 0.42), np.arange(40, 110, 1.1), np.arange(110, 330, 3.2)]).astype(np.float32)
    k = np.linspace(-1, 1, 71)
    w = 9 + 0.62 * np.maximum(0, s - 6)
    u = ((np.sign(k) * np.abs(k) ** 1.25)[None, :] * w[:, None]).astype(np.float32)
    S = np.broadcast_to(s[:, None], u.shape)
    rib = np.abs(noise(u / 26 + 0.4 * noise(S / 60, u / 40, seed=52), S / 120, seed=50))
    H = snow(u, S, False) + sst(60, 160, S) * (9 * (1 - rib * 2.2).clip(0) ** 1.6 - 2.5)    # ribs run down the lower face
    H = H - 60 * sst(300, 332, S) - 0.06 * np.maximum(0, np.abs(u) - 30)
    P = world(u, S, H)
    P[0, :, 1] -= 0.25                                                       # (tucked under the near snow)
    p, n, T = grid_mesh(P)
    A = ao(p, n, rock_solids(), (0.8, 2.0, 5.0, 11.0))
    put("low", p, n, snow_colour(p / 4, n, 0.25 + 0.75 * A), T.reshape(-1).astype(np.int32), "snow", "snow")
    s = np.arange(-9, 17.4, 0.5, np.float32)                                 # the near sheet's sides, outside the fine part
    for nm, a, b in (("side_r", -14, NU[0] + 0.14), ("side_l", NU[1] - 0.14, 16)):
        U, S = np.meshgrid(np.linspace(a, b, 22, dtype=np.float32), s, indexing="ij")
        p, n, T = grid_mesh(world(U, S, snow(U, S, False) - 0.02 - (SLAB + 0.1) * (nm == "side_l")))
        put(nm, p, n, snow_colour(p, n, 0.25 + 0.75 * ao(p, n, rock_solids(), (0.5, 1.2, 3.0, 6.0))), T.reshape(-1).astype(np.int32), "snow", "snow")


# ------------------------------------------------------------------ 5 far below: the valley in blue shade, peaks in layers, the last sun on their tops (painted into the points)
VY = -1180.0
#        x,     z,    top y, slope, ribs, seed
PEAKS = [(-900, 1700, -330, 0.95, 7, 1), (1050, 2100, -260, 0.90, 6, 2), (-760, 3300, -150, 0.92, 8, 3), (1000, 3900, -60, 0.95, 7, 4), (-1650, 2600, -60, 0.85, 7, 5), (1900, 3000, 0, 0.85, 8, 6),
         (-300, 6100, -210, 0.95, 7, 7), (-1350, 5200, 40, 0.90, 8, 8), (1500, 5900, 70, 0.95, 7, 9), (480, 7600, -20, 1.0, 8, 10), (-1000, 8300, 150, 0.95, 7, 11), (2100, 8600, 190, 0.9, 7, 12),
         (150, 10800, 170, 1.0, 8, 13), (-2300, 9600, 230, 0.9, 7, 14), (1300, 11800, 260, 0.95, 8, 15), (-1100, 12800, 300, 0.95, 7, 16)]


def valley(x, z):
    x, z = x + 90 * noise(x / 700, z / 700, seed=70), z + 90 * noise(x / 700, z / 700, seed=71)
    y = VY + 0.00010 * np.maximum(0, np.abs(x - 60 * np.sin(z / 900)) - 230) ** 2 + 18 * noise(x / 240, z / 240, seed=72)
    for px, pz, top, k, ribs, sd in PEAKS:
        d, a = np.hypot(x - px, z - pz), np.arctan2(z - pz, x - px)
        w = np.abs(((a * ribs / 2 / np.pi + 0.35 * noise(d / 420 + sd, a * 0.9, seed=80) + sd * 0.37) % 1) * 2 - 1)    # 0 = on a ridge .. 1 = in a gully
        r = d * k * (0.66 + 0.52 * w ** 0.9 * sst(0, 260, d)) * (1 - 0.18 * sst(300, 1300, d))
        y = smax(y, top - r + 34 * noise(x / 130, z / 130, seed=75 + sd) * sst(0, 200, d), 26)
    return y


def far():
    rows = np.concatenate([np.linspace(330, 1500, 60), np.linspace(1515, 5200, 170), np.linspace(5230, 13500, 150)]).astype(np.float32)
    k = np.linspace(-1, 1, 220).astype(np.float32)
    Z = np.broadcast_to(rows[:, None], (len(rows), len(k)))
    X = k[None, :] * (260 + 0.36 * rows[:, None])
    Y, e = valley(X, Z), 14.0
    P = np.stack([X, Y, Z], -1)
    N = np.stack([-(valley(X + e, Z) - valley(X - e, Z)) / 2 / e, np.ones_like(X), -(valley(X, Z + e) - valley(X, Z - e)) / 2 / e], -1)
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    sh = np.ones_like(Y)                                                     # the sun: look towards it over the mountains
    for t in np.geomspace(40, 5200, 44):
        q = P + SUN.astype(np.float32) * t
        sh = np.minimum(sh, 1 - sst(-4, 10 + 0.05 * t, valley(q[..., 0], q[..., 2]) - q[..., 1]))
    ny, nl = N[..., 1], N @ SUN.astype(np.float32)
    lit = sst(-0.06, 0.55, nl) * sh
    rockk = sst(0.80, 0.66, ny + 0.08 * noise(X / 90, Z / 90, seed=90)) * sst(VY + 260, VY + 520, Y)
    wood = sst(VY + 700, VY + 480, Y + 90 * noise(X / 200, Z / 200, seed=91)) * sst(-0.25, 0.25, noise(X / 170, Z / 170, seed=92) + 1.3 * sst(0.985, 0.9, ny))
    mix = lambda a, b, t: a + (b - a) * t[..., None]
    base = mix(mix(np.broadcast_to(hexl("#F4EFEF"), P.shape), hexl("#5C5068"), rockk), hexl("#2E4A5A"), wood)
    shade = (base * np.array((0.25, 0.27, 0.56)) + np.array((0.0, 0.0, 0.03))) * (0.85 + 0.2 * ny[..., None])
    C = mix(shade, base * np.array((1.10, 0.86, 0.60)), lit) + 4 * (lit * (1 - lit))[..., None] * base * np.array((0.10, 0.02, 0.02))
    rx = 60 * np.sin(Z / 900) + 55 * np.sin(Z / 310 + 1) + 40                # the river: a thread of light on the floor
    C = mix(C, hexl("#FFDDA6"), 0.8 * sst(26 + 0.004 * Z, 8, np.abs(X - rx)) * sst(VY + 90, VY + 40, Y))
    p, n, T = grid_mesh(P)
    put("far", p, N.reshape(-1, 3), C.reshape(-1, 3), T.reshape(-1).astype(np.int32), "far", "far valley and peaks", shadow=False)


# ------------------------------------------------------------------ the rider, the clouds, the lens, the light
def r3(v):
    return [round(float(x), 3) for x in v]


def cloud(rs, boxes):
    """heaps of the avalanche (u, s, h, radius, how many, spread) -> soft lit balls; the light in each comes from how much cloud stands between it and the sun"""
    B = []
    for u, s, h, r, n, sp in boxes:
        for _ in range(n):
            v = rs.normal(size=3)
            v, k = v / np.linalg.norm(v), sp * rs.uniform(0.45, 1.0)
            B.append([*world(np.float32(u + v[0] * k), np.float32(s + v[1] * k * 1.1), np.float32(h + abs(v[2]) * k * 0.9 - 0.15)), r * rs.uniform(0.6, 1.25)])
    B = np.array(B, np.float32)
    P, R, out = B[:, :3], B[:, 3], []
    for i in range(len(B)):
        d = P - P[i]
        t = d @ SUN
        q = np.linalg.norm(d - t[:, None] * SUN, axis=1)
        dens = (np.clip(1 - (q / (R * 1.05)) ** 2, 0, 1) * R * 0.95)[t > 0.15 * R[i]].sum()
        out.append(dict(p=r3(P[i]), r=round(float(R[i]), 3), k=round(float(rs.uniform(0.72, 0.95)), 2), sh=round(math.exp(-float(dens) * 0.75), 3), seed=round(float(rs.uniform(0, 9)), 2), a=round(float(rs.uniform(0, 6.28)), 2), nf=0.40, er=0.62, sf=0.30))
    return out


def scene():
    rs = np.random.RandomState(4)
    a, lean, back = math.radians(-11), math.radians(24), 4.5                 # he points a little to the right of the fall line and leans into the turn
    fwd, side = DOWN * math.cos(a) + LEFT * math.sin(a), LEFT * math.cos(a) - DOWN * math.sin(a)
    Yv = UP * math.cos(lean) - side * math.sin(lean)
    R = np.stack([fwd, Yv, np.cross(fwd, Yv)], 1)                            # (the file: +x = the nose of the board, +z = his chest)
    foot = world(np.float32(-0.02), np.float32(0.0), snow(np.float32(0), np.float32(0.0)) + 0.03).astype(float)
    rider = dict(file="rider.bin", kind="body", group="rider", at=dict(R=R.tolist(), p=r3(foot), size=1.36))
    eye = [0.10, back * R2 + 1.6, -back * R2]
    cam = dict(p=r3(eye), yaw=-1.0, pitch=35.0, roll=4.5, fov=65.0)
    light = dict(sun=r3(SUN), sunC=[1.10, 0.93, 0.70], M=[0.235, 0.255, 0.545], A=[0.0, 0.0, 0.028], rose=[0.055, 0.0, 0.012], fog=[14.0, 3600.0], fogK=0.95, mist=[-520.0, -1150.0, 1.7],
                 haze=[[-1.0, "#8A83C6"], [-0.60, "#9C90CC"], [-0.36, "#C09DC6"], [-0.17, "#F0B6A0"], [-0.05, "#FFD39A"], [0.04, "#FFE7B4"], [0.5, "#A9C4E6"]], glow="#FFE2A0", glowK=0.55, glowP=5,
                 contrast=0.10, sat=0.12, split=0.6, vig=0.12)
    front = [(2.15, 1.6, 0.35, 0.42, 14, 0.55), (2.9, 3.0, 0.7, 0.62, 18, 0.85), (3.6, 5.2, 0.9, 0.75, 18, 1.1), (4.5, 7.6, 1.0, 0.85, 16, 1.3), (5.6, 10.4, 0.9, 0.85, 12, 1.4), (4.6, 3.4, 1.9, 0.95, 16, 1.3), (6.2, 6.6, 2.3, 1.2, 16, 1.7), (2.0, -0.6, 0.45, 0.42, 10, 0.5), (7.6, 11.5, 1.8, 1.2, 10, 1.7)]
    behind = [(2.6, -2.8, 1.0, 0.8, 16, 1.1), (3.6, -5.0, 2.0, 1.2, 18, 1.7), (1.2, -7.6, 1.6, 1.2, 18, 1.7), (-1.6, -8.4, 1.4, 1.1, 14, 1.6), (4.6, -8.5, 3.4, 1.7, 16, 2.3), (0.6, -11.5, 3.2, 1.8, 16, 2.6), (-3.4, -11.6, 2.4, 1.5, 12, 2.0)]
    P = cloud(rs, front + behind)
    for _ in range(46):                                                      # thin streamers that tear off the front, dust over the plates
        s = rs.uniform(-1.5, 11)
        q = world(np.float32(np.interp(s, FL[:, 0], FL[:, 1]) + rs.uniform(-0.1, 1.6)), np.float32(s), np.float32(rs.uniform(0.0, 0.5)))
        P.append(dict(p=r3(q), r=round(rs.uniform(0.25, 0.6), 3), k=round(rs.uniform(0.18, 0.42), 2), sh=0.55, seed=round(rs.uniform(0, 9), 2), a=0, nf=0.5, er=0.7, sf=0.5))
    for i in range(150):                                                     # his spray: a sheet of powder thrown to the left and up from the edge of the board
        t = rs.uniform(0, 1) ** 0.8
        e = foot + fwd * rs.uniform(-0.62, 0.30) - 0.05 * UP - side * 0.02
        v = side * rs.uniform(1.6, 4.0) + UP * rs.uniform(2.6, 4.7) - fwd * rs.uniform(0.6, 2.8)
        T = 0.05 + 0.34 * t
        P.append(dict(p=r3(e + v * T + np.array((0, -4.9 * T * T, 0))), d=r3(v + np.array((0, -9.8 * T, 0))), r=round(0.05 + 0.20 * t * rs.uniform(0.5, 1.3), 3), st=round(1.5 + 1.1 * (1 - t), 2), k=round(rs.uniform(0.35, 0.8) * (1 - 0.55 * t), 2), sh=1.0, seed=round(rs.uniform(0, 9), 2), nf=0.6, er=0.75, sf=0.5, lift=0.12))
    json.dump(dict(cam=cam, light=light, tex="rider-tex.bin", meshes=list(MESH.values()) + [rider], puffs=P, shadow=[dict(c=[0, 0.3, 0.3], r=2.6, S=1400), dict(c=[0, -5, 6], r=19, S=2600), dict(c=[0, -55, 62], r=95, S=2600)]), open(os.path.join(OUT, "scene.json"), "w"))
    log("scene", len(P), "puffs, eye", eye)


if __name__ == "__main__":
    if "rocks" in JOBS or "near" in JOBS or "low" in JOBS:
        rocks("rocks" in JOBS)
    for job in ("near", "slabs", "low", "far", "scene"):
        if job in JOBS:
            globals()[job]()
    log("done")
