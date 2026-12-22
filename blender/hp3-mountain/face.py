"""THE PICTURE that decides the summit of the Halfpipe: the 45 degree face with the avalanche breaking loose, from the low game camera
(1.6 m high, 4.5 m behind him, 65 degrees upright, 390 x 844).
    blender -b --factory-startup -P face.py -- <out folder> [rocks near slabs powder low far side scene]
writes *.bin, scene.json and side.json (the same place from the side) for draw.cjs. The rider comes from rider.py."""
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
OUT, JOBS = args[0], args[1:] or ["rocks", "near", "slabs", "powder", "low", "far", "side", "scene"]
R2 = math.sqrt(0.5)
SUN = np.array(json.loads(os.environ.get("HP3_SUN", "[0.78, 0.34, 0.52]")))    # towards the sun (x = his left, y = up, z = the way he rides); HP3_SUN tries another one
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
FL = np.array([(-9, 2.3), (-6.5, 1.7), (-4.6, 1.95), (-3.2, 1.25), (-2.2, 1.45), (-1.25, 0.92), (-0.35, 1.18), (0.6, 0.86), (1.7, 1.25), (3.0, 1.10), (4.3, 1.75), (5.6, 1.60), (7.4, 2.5), (9.2, 2.4), (11.5, 3.6), (13.5, 3.7), (17, 5.4), (22, 6.5)], np.float32)
# the cracks (s, u, half width): the wide one opens right behind his board, from the broken side across his own track; thin ones shoot ahead of him
CR = [[(-1.25, 0.95, 0.27), (-0.82, 0.52, 0.24), (-1.24, 0.16, 0.22), (-0.94, -0.26, 0.19), (-1.48, -0.66, 0.145), (-1.26, -1.10, 0.115), (-1.85, -1.62, 0.085), (-1.70, -2.3, 0.05), (-2.1, -3.0, 0.02)],
      [(-1.22, 0.16, 0.10), (-1.75, 0.02, 0.075), (-2.05, 0.30, 0.055), (-2.7, 0.18, 0.035), (-3.4, 0.45, 0.015)],
      [(-1.48, -0.66, 0.07), (-1.05, -0.95, 0.055), (-0.35, -0.86, 0.045), (0.35, -1.25, 0.035), (1.3, -1.15, 0.025), (2.4, -1.6, 0.012)],
      [(0.6, 0.86, 0.12), (1.35, 0.35, 0.11), (1.25, -0.10, 0.10), (2.3, -0.62, 0.08), (2.2, -1.15, 0.065), (3.5, -1.85, 0.03)],
      [(3.0, 1.10, 0.12), (4.4, 0.55, 0.10), (5.5, 0.72, 0.08), (6.8, 0.05, 0.05), (9.2, 0.0, 0.02)]]


BREAK = [q[:2] for q in CR[0][:6]] + [(-0.4, 1.05), (-1.8, 1.2), (-2.6, 1.35), (-3.3, 1.35)]    # where the snow is breaking right now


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
    h = 0.13 * noise(u / 3.6, s / 5.5, seed=1) + far * 1.1 * noise(u / 15, s / 24, seed=2) + 0.05 * noise(u / 1.7, s / 2.6, seed=8)
    a, b = u * 0.82 + s * 0.57, -u * 0.57 + s * 0.82                         # ridges the wind has cut: long, slanting, a soft back and a sharp steep front
    a = a + 0.50 * noise(u / 2.2, s / 2.2, seed=5) + 0.10 * noise(u / 0.6, s / 0.6, seed=6)
    for lam, L, amp, sd in ((1.35, 5.2, 0.085, 21), (0.52, 2.2, 0.034, 22), (0.21, 1.1, 0.011, 23)):
        q = a / lam + 0.9 * noise(a / lam / 3, b / L, seed=sd)
        t = q - np.floor(q)
        saw = np.where(t < 0.84, (t / 0.84) ** 1.6, 1 - sst(0.84, 1.0, t))
        h = h + amp * saw * sst(-0.35, 0.35, noise(a / lam / 1.7, b / L, seed=sd + 5)) * (1 + 2.0 * far)
    walls = 1 - sst(24, 60, s)                                               # the sides bank up to the rocks
    h = h + walls * (0.30 * np.maximum(0, -u - 1.9 - 0.10 * np.maximum(0, s - 4)) ** 1.25 + 0.20 * np.maximum(0, u - 3.4 - 0.12 * np.maximum(0, s - 6)) ** 1.2)
    h = h + far * 0.10 * np.maximum(0, np.abs(u) - 0.16 * s) ** 1.15
    if fine:                                                                 # his track: a deep clean groove with a thrown-up edge
        d = u - TRACK(s) - 0.015 * noise(s * 1.4, 3.3)
        h = h + sst(0.45, 0.0, s) * (-0.19 * sst(0.215, 0.165, np.abs(d + 0.05)) + 0.012 * np.cos((d + 0.05) * 95) * sst(0.18, 0.12, np.abs(d + 0.05)) + 0.13 * np.exp(-((d - 0.27) / 0.08) ** 2) * (1 + 0.5 * noise(s * 3.1, 1.0)) + 0.03 * np.exp(-((d + 0.33) / 0.07) ** 2))
    return h


SLAB = 0.50                                                                  # how thick the slab is that breaks


def near_sdf(u, s, h):
    H, f, c = snow(u, s), fracture(u, s), cracks(u, s)
    f = f + 0.05 * noise(u * 3.3, s * 3.3, seed=12) + 0.025 * noise(u * 8, s * 8, h * 3, seed=13)
    c = c + 0.02 * noise(u * 2.5, s * 2.5, h * 9, seed=16)
    rough = 0.05 * noise(u * 2.6, s * 2.6, seed=14) + 0.03 * noise(u * 6, s * 6, seed=15)
    slab = smax(smax((h - H) * 0.86, f - 0.02, 0.05), -(c + 0.10 * np.maximum(0, H - h - 0.05)), 0.028)    # under the snow's top, this side of the break, not in a crack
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
NU, NS = (-4.9, 6.2), (-3.9, 16.6)
FU, FS = (-2.5, 2.3), (-3.3, 2.4)                                            # the fine part
DARK = hexl("#24246E")


def near():
    for name, (u0, u1), (s0, s1), lo, hi, vox, tris in (("near_fine", FU, FS, -0.90, 0.85, 0.029, 13000), ("near", NU, NS, -1.05, 1.70, 0.058, 7500)):
        g = Grid((u0, s0, lo), (u1, s1, hi), vox).fill(near_sdf).blur(1)      # a grid in (u, s, h), turned into the world afterwards
        e = 1.6 * vox

        def out(P):
            o = (P[:, 0] <= u0 + e) | (P[:, 0] >= u1 - e) | (P[:, 1] <= s0 + e) | (P[:, 1] >= s1 - e) | (P[:, 2] < lo + e)
            if name == "near":                                               # (nothing under the fine part)
                o |= (P[:, 0] > FU[0] + 0.12) & (P[:, 0] < FU[1] - 0.12) & (P[:, 1] > FS[0] + 0.12) & (P[:, 1] < FS[1] - 0.12)
            return o
        P, N, I = g.mesh(tris, drop=out)
        f, top = fracture(P[:, 0], P[:, 1]), snow(P[:, 0], P[:, 1])
        W, M = world(P[:, 0], P[:, 1], P[:, 2]), N @ AXES
        A = ao(P, N, [g.at], (0.06, 0.16, 0.4, 0.9))
        A2 = ao(W, M, rock_solids(), (0.3, 0.8, 2.0, 4.5)) if ROCKS else 1
        C = snow_colour(W, M, A * (0.35 + 0.65 * A2))
        deep = np.clip((top - P[:, 2] - 0.04) / 0.46, 0, 1)                  # in the break: layers of blue, dark at the bottom
        lay = 0.5 + 0.5 * np.sin((P[:, 2] - top) * 40 + noise(P[:, 0], P[:, 1]) * 2)
        wall = lerp(lerp(np.broadcast_to(SNOW_AO, W.shape), BLUE, sst(0.0, 0.55, deep) * (0.65 + 0.35 * lay)), DARK, sst(0.12, 0.62, deep) * np.clip(1.45 - A, 0.45, 1))
        C = lerp(C, wall, sst(0.03, 0.16, deep))
        C = lerp(C, SNOW_AO, 0.8 * sst(0.21, 0.15, np.abs(P[:, 0] - TRACK(P[:, 1]) + 0.05)) * (P[:, 1] < 0.3) * (f < 0))    # the groove: pressed snow, bluer
        put(name, W, M, C, I[::-1], "ground", "snow")                          # (u, s, h is a left-handed frame: turn the faces round)


# ------------------------------------------------------------------ 2 rock: a bundle of pointed wedges leaning on each other, thin level beds of stone across them
def tower(X, Y, Z, parts, seed, vox):
    """parts: (x, z, radius, top y, height, centre x, centre z, kind) kind 0 = a spike, 1 = a step with a flat top that carries snow"""
    w = 0.05 + 0.25 * vox
    X, Z = X + w * noise(X / 1.1, Y / 2.0, Z / 1.1, seed), Z + w * noise(X / 1.1, Y / 2.0, Z / 1.1, seed + 5)
    D, rs = None, np.random.RandomState(seed)
    bed = max(1.5, vox * 14)
    t = Y / bed + 0.10 * noise(X / 3, Z / 3, seed=seed + 2)
    t = np.abs(t - np.floor(t) - 0.5)
    groove = 0.75 * vox * sst(0.10, 0.0, t)
    for x, z, r, top, H, mx, mz, kind in parts:
        dy, d, a0 = top - Y, None, rs.uniform(0, 6.28)
        n = int(rs.choice((4, 5, 5, 6)))
        for i in range(n):                                                   # the sides: big flat planes, each with its own slope
            a = a0 + 2 * math.pi * i / n + rs.uniform(-0.35, 0.35)
            out = math.cos(a) * (x - mx) + math.sin(a) * (z - mz)            # (planes that look away from the middle lean in more)
            b = math.tan(math.radians(rs.uniform(3, 9) + (5 if out > 0 else 0)))
            q = ((X - x) * math.cos(a) + (Z - z) * math.sin(a) - r * rs.uniform(0.72, 1.15) - b * dy) / math.hypot(1, b)
            d = q if d is None else smax(d, q, 0.02 + 0.2 * vox)
        for i in range(2 if kind == 0 else 1):                               # the top: cut by steep planes to a point, or one nearly level step
            a, k = rs.uniform(0, 6.28), rs.uniform(1.3, 2.6) if kind == 0 else rs.uniform(0.12, 0.45)
            q = (Y - top + k * ((X - x) * math.cos(a) + (Z - z) * math.sin(a)) + 0.25 * r * k * (kind == 0)) / math.hypot(1, k)
            d = smax(d, q, 0.02 + 0.25 * vox)
        D = d if D is None else np.minimum(D, d)
    return D + groove


def bundle(u, s, ru, rs_, H, n, seed, side):
    """n wedges round (u, s): the tallest in the middle, low steps at the foot towards the ride. side: 1 = the ride lies on its left (+u), -1 on its right"""
    r, out = np.random.RandomState(seed), []
    for i in range(n):
        a, k = i * 2.4 + r.uniform(-0.4, 0.4), ((i + 0.3) / n) ** 0.6
        pu, ps = ru * k * math.cos(a), rs_ * k * math.sin(a)
        inner = max(0.0, side * pu / ru)
        h = H * max(0.10, 1 - 0.80 * k ** 1.3 * (0.75 + 0.45 * inner)) * r.uniform(0.80, 1.12)
        out.append((u + pu, s + ps, min(ru, rs_) * r.uniform(0.30, 0.50) * (1.1 - 0.3 * k), h, u, s, int(k > 0.55 and r.uniform() < 0.65)))
    return out


def ground_y(x, z):
    """the height of the snow under a place in the world"""
    s = np.interp(z, _z, _s)
    return float(np.interp(z, _z, _y) + snow(np.float32(x), np.float32(s), False) * 1.3)


def U_S(u, s):
    p = world(np.float32(u), np.float32(s), np.float32(0))
    return float(p[0]), float(p[1]), float(p[2])


# name: the bundle (u, s, half width, half length, height over the snow, wedges, seed, side of the ride), voxel, triangles, seed
TOWERS = {
    "rock_r1": (bundle(-8.0, 9.6, 2.3, 3.4, 16.5, 20, 3, 1), 0.075, 4200, 3),
    "rock_r2": (bundle(-8.2, 20.5, 2.6, 3.8, 13.0, 16, 9, 1), 0.12, 2000, 9),
    "rock_l1": (bundle(6.5, 18.2, 2.9, 3.8, 19.5, 20, 5, -1), 0.12, 3200, 5),
    "rock_r3": (bundle(-15.5, 40.0, 4.2, 6.0, 18.0, 15, 14, 1), 0.17, 1300, 14),
    "rock_l2": (bundle(15.0, 44.0, 4.2, 6.0, 20.0, 15, 18, -1), 0.17, 1300, 18),
    "rock_m1": (bundle(-7.5, 82.0, 5.0, 6.0, 17.0, 17, 23, 1), 0.19, 1300, 23),
    "rock_r4": (bundle(-26.0, 74.0, 7.0, 10.0, 30.0, 14, 31, 1), 0.42, 800, 31),
    "rock_l3": (bundle(25.0, 86.0, 7.0, 10.0, 32.0, 14, 37, -1), 0.42, 800, 37),
    "rock_m2": (bundle(12.0, 134.0, 7.0, 8.0, 22.0, 11, 41, -1), 0.45, 600, 41),
}
ROCK, ROCK_D, ROCK_W, ROCK_L = hexl("#5E566C"), hexl("#37325A"), hexl("#75636C"), hexl("#94858C")


def no_crumbs(P, N, I, area):
    """leave out loose patches smaller than so many square metres: they look like holes in the stone"""
    T, lab = I.reshape(-1, 3), np.arange(len(P))
    while True:
        m = lab[T].min(1)
        new = lab.copy()
        for k in range(3):
            np.minimum.at(new, T[:, k], m)
        if (new == lab).all():
            break
        lab = new
    size = np.bincount(lab[T[:, 0]], np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2, len(P))
    T = T[size[lab[T[:, 0]]] > area]
    u, i = np.unique(T, return_inverse=True)
    return P[u], N[u], i.reshape(-1).astype(np.int32)


def rocks(build=True):
    for name, (parts, vox, budget, seed) in TOWERS.items():
        pw, lo, hi = [], np.full(3, 1e9), np.full(3, -1e9)
        for u, s, r, top, mu, ms, kind in parts:
            (x, _, z), (mx, _, mz) = U_S(u, s), U_S(mu, ms)
            y = ground_y(x, z)
            pw.append((x, z, r, y + top, top, mx, mz, kind))
            R = 1.15 * r + math.tan(math.radians(11)) * (top + 1) + 0.4
            lo, hi = np.minimum(lo, (x - R, y - R - 1.2, z - R)), np.maximum(hi, (x + R, y + top + 1.3, z + R))
        cache = os.path.join(OUT, name + ".npy")
        g = Grid(lo, hi, vox)
        if build:
            g.fill(lambda X, Y, Z: tower(X, Y, Z, pw, seed, vox)).blur(1)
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
        P, N, I = g.mesh(budget, drop=lambda P: snow_solid(P) < -0.95 * big)
        A = ao(P, N, rock_solids() + [snow_solid], tuple(r * big for r in (0.2, 0.6, 1.5, 3.5)))
        band = 0.5 + 0.5 * noise(P[:, 0] / 5, P[:, 1] / (0.8 * big), P[:, 2] / 5, 6)
        t1 = np.cross(N, np.array((0.31, 0.89, 0.33), np.float32))
        t1 /= np.linalg.norm(t1, axis=1, keepdims=True) + 1e-6
        t2, e = np.cross(N, t1), 1.9 * vox                                   # how much the stone bends here: + on an edge, - in a crease
        bend = sum(g.at(P + q * e) for q in (t1, -t1, t2, -t2)) / 4 / e
        c = lerp(lerp(ROCK, ROCK_W, 0.55 * band), ROCK_L, np.maximum(0.45 * sst(0.35, 0.85, N[:, 1]), 0.75 * sst(0.10, 0.34, bend)))    # worn edges and tops are lighter
        c = lerp(ROCK_D, c, A ** 1.1 * (1 - 0.6 * sst(-0.05, -0.30, bend))) * (1.0 + 0.1 * noise(P[:, 0] / 1.3, P[:, 1] / 0.5, P[:, 2] / 1.3, 4))[:, None]
        put(name, P, N, c, I, "rock", "rocks")
        # snow on every ledge: the same rock pushed up a little and thinned, so only flat places carry it
        k = max(2, int(round(0.46 * big ** 0.6 / vox)))
        S = Grid(g.lo, g.lo + (g.n - 1) * vox, vox)
        S.n, S.D = g.n.copy(), np.full_like(g.D, 9.0)
        S.D[:, k:, :] = g.D[:, :-k, :] + 0.60 * k * vox
        S.blur(1)
        P, N, I = S.mesh(int(budget * 0.36), drop=lambda P: (g.at(P) < -0.02 * big) | (snow_solid(P) < -0.3 * big))
        P, N, I = no_crumbs(P, N, I, 1.1 * big ** 2)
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
        P, N, I = g.fill(f).blur(1).mesh(220 if dist < 8 else 130 if dist < 12 else 70)
        if len(I) < 60 or min(np.ptp((P[:, :2] - P[:, :2].mean(0)) @ np.linalg.svd(P[:, :2] - P[:, :2].mean(0), full_matrices=False)[2].T, axis=0)) < 0.75:
            continue                                                         # (no thin splinters)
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
                d = q if d is None else smax(d, q, 0.10)
            return d + 0.028 * noise(x * 4, y * 4, z * 4, seed=60 + m)
        g = Grid((-0.8,) * 3, (0.8,) * 3, 0.05).fill(f).blur(1)
        proto.append([g.mesh(q) for q in (110, 60)])
    BL = []                                                                  # u, s, h, size
    for _ in range(90):
        s, q = rs.uniform(0.4, 12), rs.uniform(0, 1)
        BL.append((np.interp(s, FL[:, 0], FL[:, 1]) + 0.1 + 2.2 * q ** 1.3, s, 0.15 + rs.uniform(0, 1) ** 1.6 * (0.9 + 1.7 * q), (0.08 + 0.27 * rs.uniform(0, 1) ** 2.2) * (0.8 + 0.5 * q)))
    BL += [(0.62, 1.9, 0.32, 0.24), (0.42, 3.1, 0.55, 0.20), (0.78, 0.9, 0.46, 0.17), (0.20, 4.2, 0.35, 0.22), (-0.35, 3.6, 0.30, 0.13), (-0.9, 4.1, 0.28, 0.16), (0.95, 2.6, 0.85, 0.20)]
    BL += [(rs.uniform(-1.6, 1.0), rs.uniform(1.5, 9), 0.05 + 0.25 * rs.uniform(0, 1), rs.uniform(0.05, 0.13)) for _ in range(46)]
    for _ in range(40):                                                      # crumbs that jump out of the crack behind him
        s, u = BREAK[rs.randint(len(BREAK))]
        if -1.45 < s < 0.9 and -0.75 < u < 0.6:                              # (not over his board)
            continue
        BL.append((u + rs.normal() * 0.16, s + rs.normal() * 0.18, rs.uniform(0, 1) ** 2 * 0.62, 0.022 + 0.085 * rs.uniform(0, 1) ** 2.5))
    for u, s, h, z in BL:
        P, N, I = proto[rs.randint(6)][0 if z * 10 / math.hypot(u, s + 4.5) > 0.42 else 1]
        Q = rot("x", rs.uniform(0, 6.28)) @ rot("y", rs.uniform(0, 6.28)) @ rot("z", rs.uniform(0, 6.28))
        w = world(np.float32(u), np.float32(s), snow(np.float32(u), np.float32(s), False) + h)
        add(P @ Q.T * z + w, N @ Q.T, lerp(np.broadcast_to(SNOW_AO, P.shape), SNOW, 0.72 + 0.28 * noise(P[:, 0] * 3, P[:, 1] * 3, P[:, 2] * 3, 9)), I)
    put("slabs", np.concatenate(PP), np.concatenate(NN), np.concatenate(CC), np.concatenate(II), "snow", "avalanche pieces")


# ------------------------------------------------------------------ the powder cloud: a boiling body, solid enough to throw a shadow (draw.cjs gives it a soft edge)
#         u,   s,   h, radius: a wall that breaks over towards him, tall ahead on the left and close beside him; low where the sun reaches him
HEAP = [(2.6, 5.2, 0.4, 0.95), (3.3, 6.2, 1.4, 1.25), (2.4, 6.9, 0.7, 0.95), (3.6, 7.6, 2.6, 1.5), (2.7, 8.1, 1.7, 1.15), (4.6, 7.2, 3.6, 1.8), (3.5, 9.2, 3.6, 1.6), (4.6, 9.4, 5.0, 1.9), (3.3, 10.4, 1.6, 1.4), (5.8, 9.0, 6.2, 2.0),
        (4.4, 11.6, 3.0, 1.7), (5.8, 11.5, 5.0, 2.1), (5.0, 13.6, 1.6, 1.6), (6.6, 13.6, 3.6, 2.1), (7.2, 11.2, 7.4, 2.1),
        (2.8, 8.4, 3.9, 0.95), (2.7, 8.9, 5.0, 1.15), (3.2, 9.4, 6.2, 1.35), (4.4, 9.8, 7.1, 1.5), (2.1, 9.4, 6.0, 1.15), (1.5, 9.5, 6.3, 0.95), (1.05, 9.5, 5.9, 0.70),
        (2.3, 1.9, 0.25, 0.70), (1.95, 0.7, 0.05, 0.50), (2.35, -0.5, 0.15, 0.62), (1.85, -1.5, 0.10, 0.42), (1.9, 3.2, 0.25, 0.60), (2.6, 3.4, 0.9, 0.95)]    # the last ones = the crest that leans over towards him

# behind him and beside the lens: from the low camera only its shadow shows, on the snow at the foot of the picture; the side picture shows it all
BACK = [(3.1, -2.75, 1.0, 1.25), (4.0, -2.9, 2.5, 1.5), (3.2, -4.4, 1.4, 1.5), (4.6, -4.6, 3.8, 1.9), (2.7, -6.0, 0.9, 1.4), (5.4, -2.6, 3.9, 1.5), (3.9, -6.6, 3.2, 2.0), (2.3, -8.0, 1.6, 1.7), (0.6, -8.9, 1.0, 1.6), (3.0, -9.0, 4.2, 2.3), (0.9, -10.4, 3.2, 2.1),
        (-1.2, -10.2, 1.2, 1.7), (-1.6, -12.4, 3.2, 2.4), (1.6, -12.6, 5.6, 2.6), (-3.4, -11.4, 1.2, 1.7), (4.6, -11.6, 6.2, 2.6)]


def boil(X, Y, Z, heap=None):
    d = None
    P = [(*U_S(u, s), r, h) for u, s, h, r in (heap or HEAP)]
    wx, wy = 0.35 * noise(X / 1.6, Y / 1.6, Z / 1.6, 50), 0.35 * noise(X / 1.6, Y / 1.6, Z / 1.6, 51)
    for x, y, z, r, h in P:
        q = np.sqrt((X + wx - x) ** 2 + (Y + wy - y - h * R2) ** 2 + (Z - z - h * R2) ** 2) - r
        d = q if d is None else smin(d, q, 0.16)
    b = 0
    for lam, amp, sd in ((1.05, 0.66, 52), (0.50, 0.36, 53), (0.24, 0.17, 54)):    # round heads with sharp creases between them, big and small
        b = b + amp * (np.abs(noise(X / lam, Y / lam, Z / lam, sd)) - 0.25)
    return d - b


def powder():
    for name, heap, vox, tris in (("cloud", HEAP, 0.062, 1500), ("cloud_back", BACK, 0.10, 1200)):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for u, s, h, r in heap:
            p = world(np.float32(u), np.float32(s), np.float32(h))
            lo, hi = np.minimum(lo, p - r - 0.7), np.maximum(hi, p + r + 0.7)
        g = Grid(lo, hi, vox).fill(lambda X, Y, Z: boil(X, Y, Z, heap), 16).blur(1)
        log("cloud volume", [int(q) for q in g.n])
        P, N, I = g.mesh(tris, drop=lambda P: snow_solid(P) < -0.3)
        A = ao(P, N, [g.at], (0.12, 0.35, 0.9, 2.0))
        put(name, P, N, np.repeat(A[:, None], 3, 1), I, "shade", "avalanche shadow body")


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
    s = np.concatenate([np.arange(16.4, 40, 0.42), np.arange(40, 110, 1.1), np.arange(110, 330, 3.2)]).astype(np.float32)
    k = np.linspace(-1, 1, 71)
    w = 9 + 0.62 * np.maximum(0, s - 6)
    u = ((np.sign(k) * np.abs(k) ** 1.25)[None, :] * w[:, None]).astype(np.float32)
    S = np.broadcast_to(s[:, None], u.shape)
    rib = np.sqrt(noise(u / 48 + 0.4 * noise(S / 60, u / 40, seed=52), S / 150, seed=50) ** 2 + 0.01)
    H = snow(u, S, False) + sst(60, 160, S) * (10 * (1 - rib * 1.6).clip(0) ** 1.4 - 3.0)    # ribs run down the lower face
    H = H - 45 * sst(270, 332, S) ** 1.5 - 0.06 * np.maximum(0, np.abs(u) - 30)
    P = world(u, S, H)
    P[0, :, 1] -= 0.25                                                       # (tucked under the near snow)
    p, n, T = grid_mesh(P)
    from vol import decimate
    q, T2 = decimate(p, T, 9000)
    i = np.concatenate([((p[None] - q[a:a + 200, None]) ** 2).sum(2).argmin(1) for a in range(0, len(q), 200)])    # (each kept point takes the normal of the full sheet)
    p, n, T = q, n[i], T2
    A = ao(p, n, rock_solids(), (0.8, 2.0, 5.0, 11.0))
    put("low", p, n, snow_colour(p / 4, n, 0.25 + 0.75 * A), T.reshape(-1).astype(np.int32), "snow", "snow")
    s = np.arange(-9, 17.0, 0.5, np.float32)                                 # the near sheet's sides, outside the fine part
    for nm, a, b in (("side_r", -14, NU[0] + 0.14), ("side_l", NU[1] - 0.14, 16)):
        U, S = np.meshgrid(np.linspace(a, b, 14, dtype=np.float32), s[::2], indexing="ij")
        p, n, T = grid_mesh(world(U, S, snow(U, S, False) - 0.02 - (SLAB + 0.1) * (nm == "side_l")))
        put(nm, p, n, snow_colour(p, n, 0.25 + 0.75 * ao(p, n, rock_solids(), (0.5, 1.2, 3.0, 6.0))), T.reshape(-1).astype(np.int32), "snow", "snow")


# ------------------------------------------------------------------ 5 far below: the valley in blue shade, peaks in layers, the last sun on their tops (painted into the points)
VY = -1500.0
#        x,     z, degrees under his eyes, slope, ribs, seed
PEAKS = [(x, z, 4.8 - z * math.tan(math.radians(a)), k, n, sd) for x, z, a, k, n, sd in (
    (-900, 1700, 16.0, 0.95, 7, 1), (1080, 2100, 15.0, 0.92, 6, 2), (-760, 3300, 11.4, 0.95, 8, 3), (1050, 3900, 10.4, 1.0, 7, 4), (-1650, 2600, 10.5, 0.9, 7, 5), (1900, 3000, 10.5, 0.9, 8, 6), (-300, 6100, 10.2, 1.0, 7, 7), (-1350, 5200, 8.6, 0.95, 8, 8),
    (1500, 5900, 8.3, 1.0, 7, 9), (520, 7600, 9.0, 1.05, 8, 10), (-1000, 8300, 7.6, 1.0, 7, 11), (2100, 8600, 7.2, 0.95, 7, 12), (150, 10800, 8.0, 1.05, 8, 13), (-2300, 9600, 7.0, 0.95, 7, 14), (1300, 11800, 7.0, 1.0, 8, 15), (-1100, 12800, 6.8, 1.0, 7, 16))]


def valley(x, z, cap=1e9):
    """cap: how high the sides of the valley may rise"""
    x0, z0 = x, z
    x, z = x + 90 * noise(x / 700, z / 700, seed=70), z + 90 * noise(x / 700, z / 700, seed=71)
    y = VY - 0.05 * np.maximum(0, z - 4000) + np.minimum(cap, 0.00012 * np.maximum(0, np.abs(x - 60 * np.sin(z / 900)) - 200) ** 2) + 14 * noise(x / 240, z / 240, seed=72)
    base = y
    for px, pz, top, k, ribs, sd in PEAKS:
        d, a = np.hypot(x - px, z - pz), np.arctan2(z - pz, x - px)
        w = np.sqrt((((a * ribs / 2 / np.pi + 0.35 * noise(d / 420 + sd, a * 0.9, seed=80) + sd * 0.37) % 1) * 2 - 1) ** 2 + 0.006)    # 0 = on a ridge .. 1 = in a gully
        y = smax(y, top - d * k * (0.66 + 0.55 * w ** 0.9 * sst(0, 260, d)) * (1 - 0.18 * sst(300, 1300, d)), 14)
    up = sst(40, 330, y - base)                                              # high up: sharp ribs and gullies, big and small
    for lam, amp, sd in ((330, 74, 73), (150, 36, 74), (70, 15, 75)):
        n = noise(x0 / lam + 0.5 * noise(x0 / lam, z0 / lam, seed=sd + 9), z0 / lam, seed=sd)
        y = y + up * amp * ((1 - np.sqrt(n * n + 0.002) * 1.5) - 0.45)
    return y


def far(name="far", rot_y=0.0, nr=820, nk=420, wide=0.34, cap=1e9):
    """rot_y: the finished sheet is turned by this much (for the side picture), so its light is painted for that"""
    sun = SUN @ np.array([[math.cos(rot_y), 0, math.sin(rot_y)], [0, 1, 0], [-math.sin(rot_y), 0, math.cos(rot_y)]])
    rows, k = np.geomspace(330, 13500, nr).astype(np.float32), np.linspace(-1, 1, nk).astype(np.float32)
    Z = np.broadcast_to(rows[:, None], (len(rows), len(k)))
    half = lambda z: 200 + wide * z
    X = k[None, :] * half(rows)[:, None]
    Y = np.concatenate([valley(X[a:a + 60], Z[a:a + 60], cap) for a in range(0, len(rows), 60)])
    P = np.stack([X, Y, Z], -1)
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    N = np.where(N[..., 1:2] < 0, -N, N)
    N /= np.linalg.norm(N, axis=2, keepdims=True)

    def high(x, z):                                                          # the height under any place, from the sheet itself
        i = np.clip(np.log(np.maximum(z, 331) / 330) / math.log(13500 / 330) * (len(rows) - 1), 0, len(rows) - 1.001)
        j = np.clip((x / half(z) + 1) / 2 * (len(k) - 1), 0, len(k) - 1.001)
        a, b = i.astype(int), j.astype(int)
        f, h = i - a, j - b
        return (Y[a, b] * (1 - h) + Y[a, b + 1] * h) * (1 - f) + (Y[a + 1, b] * (1 - h) + Y[a + 1, b + 1] * h) * f
    sh = np.ones_like(Y)                                                     # the sun: look towards it over the mountains
    for t in np.geomspace(50, 2600, 40):
        q = P + sun.astype(np.float32) * t
        sh = np.minimum(sh, 1 - sst(-4, 12 + 0.04 * t, high(q[..., 0], q[..., 2]) - q[..., 1]))
    ny, nl = N[..., 1], N @ sun.astype(np.float32)
    lit = sst(-0.06, 0.55, nl) * sh
    rockk = sst(0.74, 0.60, ny + 0.10 * noise(X / 90, Y / 60, Z / 90, seed=90)) * sst(VY + 200, VY + 420, Y)
    wood = sst(VY + 560, VY + 400, Y + 90 * noise(X / 200, Z / 200, seed=91)) * sst(-0.25, 0.25, noise(X / 170, Z / 170, seed=92) + 1.3 * sst(0.985, 0.9, ny))
    mix = lambda a, b, t: a + (b - a) * t[..., None]
    base = mix(mix(np.broadcast_to(hexl("#F4EFEF"), P.shape), hexl("#4B4260"), rockk * 0.92), hexl("#2A4456"), wood)
    shade = (base * np.array((0.25, 0.27, 0.56)) + np.array((0.0, 0.0, 0.03))) * (0.85 + 0.2 * ny[..., None])
    C = mix(shade, base * np.array((1.22, 0.92, 0.62)), lit) + 4 * (lit * (1 - lit))[..., None] * base * np.array((0.10, 0.02, 0.02))
    rx = 60 * np.sin(Z / 900) + 55 * np.sin(Z / 310 + 1) + 40                # the river: a thread of light on the floor
    C = mix(C, hexl("#FFDDA6"), 0.8 * sst(26 + 0.004 * Z, 8, np.abs(X - rx)) * sst(VY + 90, VY + 40, Y))
    p, n, T = grid_mesh(P)
    at = dict(at=dict(turn=rot_y)) if rot_y else {}
    put(name, p, N.reshape(-1, 3), C.reshape(-1, 3), T.reshape(-1).astype(np.int32), "far", "far valley and peaks", shadow=False, **at)


def side():
    """what only the side picture needs: the face above him, a cut-away bank on the lens's side, another piece of the far world"""
    s, u = np.arange(-60, -3.4, 0.45, np.float32), np.linspace(-14, 13, 60, dtype=np.float32)
    U, S = np.meshgrid(u, s, indexing="ij")
    cut = lambda U, S: snow(np.clip(U, -4.9, 6.2), S) - 0.42 * np.maximum(0, -U - 4.9) ** 1.4 - 0.30 * np.maximum(0, U - 6.0) ** 1.5    # (both sides fall away, so the valley shows behind him)
    p, n, T = grid_mesh(world(U, S, cut(U, S) - 0.02 - (SLAB + 0.1) * sst(-0.1, 0.2, fracture(U, S)) * (S > -9)))
    put("x_up", p, n, snow_colour(p, n, np.ones(len(p))), T.reshape(-1).astype(np.int32), "ground", "snow")
    U, S = np.meshgrid(np.linspace(-15, NU[0] + 0.14, 20, dtype=np.float32), np.arange(-4, 40, 0.5, np.float32), indexing="ij")
    p, n, T = grid_mesh(world(U, S, cut(U, S) - 0.02))
    put("x_bank", p, n, snow_colour(p, n, np.ones(len(p))), T.reshape(-1).astype(np.int32), "ground", "snow")
    U, S = np.meshgrid(np.linspace(NU[1] - 0.16, 13, 16, dtype=np.float32), np.arange(-4, 40, 0.5, np.float32), indexing="ij")
    p, n, T = grid_mesh(world(U, S, cut(U, S) - 0.04 - SLAB - 0.1))
    put("x_over", p, n, snow_colour(p, n, np.ones(len(p))), T.reshape(-1).astype(np.int32), "snow", "snow")
    far("x_far", math.radians(88), 520, 420, 0.75, 220)


# ------------------------------------------------------------------ the rider, the clouds, the lens, the light
def r3(v):
    return [round(float(x), 3) for x in v]


def scene():
    rs = np.random.RandomState(4)
    a, lean, back = math.radians(-11), math.radians(24), 4.5                 # he points a little to the right of the fall line and leans into the turn
    fwd, side = DOWN * math.cos(a) + LEFT * math.sin(a), LEFT * math.cos(a) - DOWN * math.sin(a)
    Yv = UP * math.cos(lean) - side * math.sin(lean)
    R = np.stack([fwd, Yv, np.cross(fwd, Yv)], 1)                            # (the file: +x = the nose of the board, +z = his chest)
    foot = world(np.float32(-0.02), np.float32(0.0), snow(np.float32(0), np.float32(0.0)) + 0.03).astype(float)
    rider = dict(file="rider.bin", kind="body", group="rider", at=dict(R=R.tolist(), p=r3(foot), size=1.42))
    eye = [0.10, back * R2 + 1.6, -back * R2]
    cam = dict(p=r3(eye), yaw=-3.2, pitch=36.0, roll=4.5, fov=65.0)
    light = dict(sun=r3(SUN), sunC=[1.10, 0.93, 0.70], M=[0.235, 0.255, 0.545], A=[0.0, 0.0, 0.028], rose=[0.055, 0.0, 0.012], fog=[14.0, 6200.0], fogK=0.95, mist=[-700.0, -1450.0, 2.4],
                 haze=[[-1.0, "#9A92D2"], [-0.60, "#B0A2D8"], [-0.36, "#D2ADCE"], [-0.17, "#F4BEA6"], [-0.05, "#FFD39A"], [0.04, "#FFE7B4"], [0.5, "#A9C4E6"]], glow="#FFE2A0", glowK=0.85, glowP=4,
                 contrast=0.10, sat=0.12, split=0.6, vig=0.12, cloud=['#ffeec6', '#f2c3b0', '#786dbd', '#352f80'], hero=0.9, fill=[-0.55, 0.45, -0.70], fillK=0.60, snowFill=0.55)
    B = []                                                                   # the boiling front: lit balls of snow, big ones behind, small ones in front (position, radius)
    for u, s, h, r in HEAP + BACK:
        if (u, s, h, r) == BACK[0]:
            nw = len(B)
        B.append((world(np.float32(u), np.float32(s), np.float32(h)), r * 0.98, None))
        n, big = int(5 + 7 * r) if h < 5.5 else int(4 + 4 * r), h >= 5.5
        for i in range(n):
            v = rs.normal(size=3)
            v[1] -= 0.7                                                      # (more of them where the lens looks)
            v = v / np.linalg.norm(v)
            z = r * rs.uniform(0.44 if big else 0.30, 0.68 if big else 0.62)
            B.append((world(np.float32(u + v[0] * r * 0.85), np.float32(s + v[1] * r * 0.85), np.float32(max(0.1, h + v[2] * r * 0.85))), z, v @ AXES))
    for i in range(70):                                                      # its foot runs ahead over the snow
        s = rs.uniform(2.6, 11)
        z = rs.uniform(0.12, 0.36)
        B.append((world(np.float32(1.35 + 0.11 * max(0, s - 6) + rs.uniform(-0.25, 1.0) + 0.5 * max(0, 4.2 - s)), np.float32(s), np.float32(z * 0.6 + rs.uniform(0, 0.5))), z, None))
    nb = len(B) - 70                                                         # balls nw .. nb belong to the part behind him
    C, R = np.array([b[0] for b in B]), np.array([b[1] for b in B])
    P = []
    for i in range(len(B)):                                                  # how much cloud stands between this ball and the sun, and over it
        d = C - C[i]
        dens = []
        for ax, z in ((SUN, 0.45), (np.array((0, 1.0, 0)), 0.2)):
            t = d @ ax
            q = np.linalg.norm(d - t[:, None] * ax, axis=1)
            dens.append((np.clip(1 - (q / R) ** 2, 0, 1) * np.minimum(R, np.maximum(0, t)))[t > z * R[i]].sum())
        tip = max(0.0, 1.5 - C[i] @ LEFT) * (C[i] @ UP - snow(np.float32(0), np.float32(9)) > 4)
        P.append(dict(ball=1, g="back" if nw <= i < nb else "wall", tear=round(0.22 + 0.16 * min(1.0, tip), 2), **(dict(pn=r3(B[i][2])) if B[i][2] is not None else {}), p=r3(C[i]), r=round(float(R[i]), 3), k=1, sh=round(math.exp(-0.62 * dens[0]), 3), ao=round(math.exp(-0.42 * dens[1]), 3), seed=round(rs.uniform(0, 9), 2), a=round(rs.uniform(0, 6.28), 2)))
    for u, s, h, r in HEAP + BACK:                                           # thin powder round it
        for _ in range(3):
            v = rs.normal(size=3)
            v = v / np.linalg.norm(v)
            q = world(np.float32(u + v[0] * r * 1.1), np.float32(s + v[1] * r * 1.1), np.float32(max(0.05, h + v[2] * r * 1.1)))
            P.append(dict(g="back" if s < -2.7 else "wall", p=r3(q), r=round(r * rs.uniform(0.6, 1.0), 3), k=round(rs.uniform(0.12, 0.28), 2), sh=0.8, seed=round(rs.uniform(0, 9), 2), a=round(rs.uniform(0, 6.28), 2), nf=0.20, er=0.40, sf=0.95, bm=0.03))
    for _ in range(40):                                                      # dust over the plates, streamers that run ahead over the snow
        s = rs.uniform(-2.6, 12)
        q = world(np.float32(np.interp(s, FL[:, 0], FL[:, 1]) + rs.uniform(-0.2, 1.8)), np.float32(s), np.float32(rs.uniform(0.0, 0.4)))
        P.append(dict(p=r3(q), r=round(rs.uniform(0.3, 0.75), 3), k=round(rs.uniform(0.15, 0.36), 2), sh=0.55, seed=round(rs.uniform(0, 9), 2), a=0, nf=0.22, er=0.5, sf=0.9, bm=0.03))
    for i in range(46):                                                      # the crest is torn off by its own speed: long rags of powder that fly ahead of it
        q = world(np.float32(rs.uniform(0.5, 2.6)), np.float32(rs.uniform(8.8, 10.2)), np.float32(rs.uniform(5.6, 7.6)))
        P.append(dict(g="wall", p=r3(q), d=[-0.75, -0.42 - 0.3 * rs.uniform(0, 1), 0.45], r=round(rs.uniform(0.5, 1.1), 3), st=1.9, k=round(rs.uniform(0.05, 0.14), 2), c='#F6D3BE', c2='#A99AD4', seed=round(rs.uniform(0, 9), 2), nf=0.07, er=0.3, sf=1.0))
    for i in range(170):                                                     # the slab lets go: powder shoots up out of the crack behind his board and out of the break
        s, u = BREAK[rs.randint(len(BREAK))]
        if -1.45 < s < 0.9 and -0.75 < u < 0.6:
            continue
        t, v = rs.uniform(0, 1), np.array((rs.normal() * 0.45 + 0.35, 1.0, rs.normal() * 0.45 - 0.2))
        q = world(np.float32(u + rs.normal() * 0.10), np.float32(s + rs.normal() * 0.12), np.float32(-0.10)) + v * (0.10 + 0.75 * t ** 1.4)
        P.append(dict(p=r3(q), d=r3(v), r=round(0.06 + 0.17 * t, 3), st=round(2.6 - 1.2 * t, 2), k=round(rs.uniform(0.24, 0.55) * (1 - 0.6 * t), 2), c='#FFE8C2', c2='#9C90D2', seed=round(rs.uniform(0, 9), 2), nf=0.22, er=0.2, sf=0.95))
    for i in range(26):                                                      # the crest's tip has no hard end: it smokes
        q = world(np.float32(rs.uniform(0.1, 1.5)), np.float32(rs.uniform(8.6, 9.6)), np.float32(rs.uniform(5.2, 6.5)))
        P.append(dict(g="wall", p=r3(q), d=[-0.8, -0.5, 0.3], r=round(rs.uniform(0.35, 0.8), 3), st=1.7, k=round(rs.uniform(0.08, 0.20), 2), c='#EBC4C0', c2='#8F83CC', seed=round(rs.uniform(0, 9), 2), nf=0.07, er=0.3, sf=1.0))
    for u, s, h, L in ((-4.6, 8.0, 11.4, 1.0), (7.6, 19.0, 12.8, 1.6), (-8.2, 20.0, 12.4, 1.4)):    # the wind blows snow off the tops, away from the sun
        x, y, z = U_S(u, s)
        for i in range(9):
            q = np.array((x, y + h, z)) + np.array((-0.55, 0.10, -0.30)) * i * 0.42 * L + rs.normal(size=3) * 0.10 * i * L * 0.4
            P.append(dict(g="wall", p=r3(q), d=[-0.8, 0.12, -0.4], r=round((0.35 + 0.11 * i) * L, 3), st=1.9, k=round(0.42 * (1 - i / 11), 2), sh=1.0, seed=round(rs.uniform(0, 9), 2), nf=0.3, er=0.6, sf=0.8, lift=0.1))
    clods = []
    for i in range(340):                                                     # his spray: a sheet of powder thrown to the left and up from the edge of the board
        t = rs.uniform(0, 1) ** 0.75
        e = foot + fwd * rs.uniform(-0.60, 0.42) - 0.04 * UP
        w = float(np.clip(rs.normal(), -1.2, 1.5))                                                      # (a curved sheet, not a mist: most of it flies nearly the same way)
        v = side * (3.3 + 0.55 * w) + UP * (4.3 - 0.75 * w + 0.25 * rs.normal()) - fwd * (1.3 + 0.4 * rs.normal())
        T = 0.02 + 0.40 * t ** 1.15
        q, d = e + v * T + np.array((0, -4.9 * T * T, 0)), v + np.array((0, -9.8 * T, 0))
        if i < 60:
            clods.append((q, 0.016 + 0.035 * rs.uniform(0, 1) ** 2))
        P.append(dict(p=r3(q), d=r3(d), r=round(0.03 + 0.12 * t * rs.uniform(0.5, 1.4), 3), st=round(1.6 + 1.7 * (1 - t), 2), k=round(rs.uniform(0.34, 0.78) * (1 - 0.85 * t ** 1.4), 2), c='#FFF3D2', c2='#F6D2B4', seed=round(rs.uniform(0, 9), 2), nf=0.22, er=0.12, sf=0.95, lift=0.16))
    clods += [(foot + fwd * rs.uniform(-1.6, -0.6) + side * rs.uniform(-0.2, 1.2) + UP * rs.uniform(0.02, 0.25), 0.014 + 0.03 * rs.uniform(0, 1) ** 2) for _ in range(16)]
    ico = Grid((-1.3,) * 3, (1.3,) * 3, 0.2).fill(lambda x, y, z: np.sqrt(x * x + y * y * 1.4 + z * z) - 0.85 + 0.25 * noise(x * 1.4, y * 1.4, z * 1.4, 77)).mesh(20)
    pp, nn, ii = [np.concatenate(q) for q in zip(*[(ico[0] * r + c.astype(np.float32), ico[1], ico[2] + k * len(ico[0])) for k, (c, r) in enumerate(clods)])]
    put("clods", pp, nn, np.broadcast_to(SNOW, pp.shape), ii, "snow", "spray clods")
    m = lambda ok: [v for k, v in MESH.items() if ok(k)] + [rider]
    maps = lambda *q: [dict(c=c, r=r, S=S) for c, r, S in q]
    x, y, z = world(np.float32(-10.5), np.float32(-0.35), np.float32(2.9))
    json.dump(dict(cam=dict(p=r3((x, y, z)), yaw=90.0, pitch=6.5, roll=0.0, fov=33.0), light=dict(light, hero=1.7, bump=0.026, cloudUp=0.12, cloudBump=0.08, cloud=['#ffeec6', '#f2c3b0', '#8a7ec8', '#443c94'], fill=[-0.9, 0.45, -0.1], fog=[30.0, 6200.0]), tex="rider-tex.bin", meshes=m(lambda k: k not in ("cloud", "side_r", "side_l", "low") and not k.startswith("rock") and k != "far"),
                   puffs=[q for q in P if q.get("g") != "wall"], shadow=maps(([0, 0.3, 0.3], 2.6, 1400), ([0, 2, -2], 19, 2600), ([0, -30, 30], 95, 2600))), open(os.path.join(OUT, "side.json"), "w"))
    P = [q for q in P if q.get("g") != "back"]
    json.dump(dict(cam=cam, light=light, tex="rider-tex.bin", meshes=m(lambda k: not k.startswith("x_")), puffs=P, shadow=[dict(c=[0, 0.3, 0.3], r=2.6, S=1400), dict(c=[0, -5, 6], r=19, S=2600), dict(c=[0, -55, 62], r=95, S=2600)]), open(os.path.join(OUT, "scene.json"), "w"))
    log("scene", len(P), "puffs, eye", eye)


if __name__ == "__main__":
    if "rocks" in JOBS or "near" in JOBS or "low" in JOBS:
        rocks("rocks" in JOBS)
    for job in ("near", "slabs", "powder", "low", "far", "side", "scene"):
        if job in JOBS:
            globals()[job]()
    log("done")
