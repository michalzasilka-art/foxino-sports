"""Jungle Climb wall tiles (B3, climb2): 4 variants per zone, vertex-coloured moss, smooth.

  blender -b --factory-startup -P climb2_wall.py -- <models_out_dir> [<blend_out>] [<tex_work_dir>]

Writes climb2-wall-s1.glb .. climb2-wall-s5.glb, each with nodes SM_ClimbWall_S<k>_A .. _D (all at the origin; the same
node and material names as climb-wall-s*.glb, so climb.js reads them as it reads those). No ice: every zone is rock.
  S1 jungle floor rock: rounded boulders, earth in the seams, roots over the rock, moss on the tops
  S2 huge grey boulders: big domes, deep cracks filled with thick bright moss, moss caps
  S3 overgrown old stone: blocks in courses (no symbols), mossy joints, moss on the block tops
  S4 misty canopy rock: rounded vertical flutes, damp, mostly moss
  S5 sunny rock: stepped warm slabs, grass on every step
Each zone's four tiles share one material M_ClimbWall_S<k> carrying the zone's detail pair from climb_detail.py
(J1..J5): a greyscale grain (baseColorTexture, multiplies the vertex colours) and a normal map from the same heights,
WebP (grain 512 px, normal 256 px), REPEAT, one repeat per 2 m (the tiles' own UVs: x/2, z/2). grainMean (linear) is in
the material's extras: multiply the colour by 1/grainMean to keep the brightness.

Tile contract (the same as climb-wall):
  plane x in [-2, 2], z in [0, 4] (GLB: XY plane, +Y up), face toward Blender -Y (GLB +Z), origin bottom centre, a
  welded 33 x 33 grid (2048 triangles). Every edge carries the same profile with zero slope across it and the same
  colours, so tiles fit side by side and on top of each other in any order and mirrored. Relief BEHIND the face plane:
  -0.15 m .. +0.02 m. Quarter turns: S1 and S2 only (S3 courses, S4 flutes and S5 steps have an up; 180 is fine).
  S3: its blocks are 1 m courses (4 a tile) and every joint lies on a 0.5 m grid line, so all three of the game's
  detail levels keep them; its tile edges are joints (top/bottom) and half blocks shared with the neighbour (sides).
"""
import math
import os
import random
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""
TEXDIR = argv[2] if len(argv) > 2 else tempfile.mkdtemp(prefix="climb2_tex_")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import climb_detail  # noqa: E402

TEX_RES = 512                                # the grain; the normal map is half that
TEX_Q = {"grain": 70, "normal": 80}          # WebP quality

TILE = 4.0
N = 32                      # 32 x 32 quads = 2048 triangles a tile
CELL = TILE / N
EDGE_W = 0.8                # edge blend band (m)
LO, HI = -0.15, 0.02        # relief range (m, + toward the climber)
VARIANTS = "ABCD"


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def mix3(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def srgb(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def fbm(p, octaves=4, lac=2.0, gain=0.5):
    a, f, s = 1.0, 1.0, 0.0
    for _ in range(octaves):
        s += a * noise.noise(p * f)
        a *= gain
        f *= lac
    return s


def soft_clip(x, lo=LO, hi=HI, k=0.025):
    """smooth min/max: keeps the relief inside [lo, hi] without flat plateaus or kinks"""
    x = hi - k * math.log1p(math.exp((hi - x) / k)) if (hi - x) / k < 30 else x
    x = lo + k * math.log1p(math.exp((x - lo) / k)) if (x - lo) / k < 30 else x
    return x


# ---------------------------------------------------------------- the edge machinery (as climb_wall.py)
def tile_field(u, v, f_inner, f_edge, oriented=False, off=17.0):
    h = TILE / 2
    dists = (u + h, h - u, v, TILE - v)
    ts = (v / TILE, v / TILE, (u + h) / TILE, (u + h) / TILE)
    s = [smooth01(d / EDGE_W) for d in dists]
    inner = s[0] * s[1] * s[2] * s[3]
    if inner >= 1.0 - 1e-9:
        return f_inner(u, v)
    num = wsum = 0.0
    for k, (d, t, sk) in enumerate(zip(dists, ts, s)):
        w = 1.0 - sk
        if w <= 0.0:
            continue
        ph = smooth01(t)
        y = d * d / EDGE_W
        if oriented and k < 2:
            e = 0.5 * (f_edge(y + off, TILE * ph) + f_edge(y + off, TILE * (1 - ph)))
        else:
            e = 0.5 * (f_edge(TILE * ph - h + off, y + 31.0) + f_edge(TILE * (1 - ph) - h + off, y + 31.0))
        num += w * e
        wsum += w
    bnd = num / wsum
    return (inner * f_inner(u, v) if inner > 0 else 0.0) + (1.0 - inner) * bnd


def inner_weight(u, v, band=EDGE_W):
    h = TILE / 2
    out = 1.0
    for d in (u + h, h - u, v, TILE - v):
        out *= smooth01(d / band)
    return out


BASE = 0.0                  # (the zones' relief functions below give absolute depths)


# ---------------------------------------------------------------- S3: the old stone blocks (exact at the edges by design)
COURSE = 1.0                # 4 courses a tile (1.08 m in the game, which stretches a tile to 4.32 m)
EDGE_HALF = (0.5, 1.0, 1.0, 0.5)   # half-width of the block centred on each side edge, per course: symmetric (c <-> 3 - c)
JOINT_D = -0.135            # the joint bottom
BEVEL = 0.15                # the rounded block edge
_COURSES = {}


def courses(sd):
    """the joints of each course for one variant: x positions on the 0.5 m grid, the edge blocks fixed, the inside
    filled with 1 / 1.5 / 2 m blocks, staggered against the courses above and below"""
    if sd in _COURSES:
        return _COURSES[sd]
    best = None
    for attempt in range(60):
        rng = random.Random(int(sd * 1000) + attempt)
        js = []
        for c in range(4):
            a, b = -(2 - EDGE_HALF[c]), 2 - EDGE_HALF[c]
            pts, x = [a], a
            while b - x > 2.0 + 1e-6:
                x += rng.choice((1.0, 1.5, 1.5, 2.0))
                if b - x < 0.99:
                    x = b - 1.0 if b - (x - 0.5) >= 1.0 else x - 0.5
                pts.append(x)
            if pts[-1] < b - 1e-6:
                pts.append(b)
            if len(pts) == 2 and abs(b - a - 2.0) < 1e-6 and rng.random() < 0.6:
                pts.append(0.0)                              # a 2 m span: two 1 m blocks, or one long one
            js.append(sorted(set(round(p * 2) / 2 for p in pts)))
        stack = sum(1 for c in range(3) for p in js[c] for q in js[c + 1] if abs(p - q) < 1e-6)
        if best is None or stack < best[0]:
            best = (stack, js)
    _COURSES[sd] = best[1]
    return best[1]


def hh(*a):
    s = math.sin(sum(x * k for x, k in zip(a, (12.9898, 78.233, 37.719, 4.581))) + 0.31) * 43758.5453
    return s - math.floor(s)


def block_at(u, v, sd, sd0):
    """(distance to the nearest joint, a per-block value 0..1, edge block?) at a point"""
    c = min(3, max(0, int(v // COURSE)))
    dv = min(v - c * COURSE, (c + 1) * COURSE - v)
    js = courses(sd)[c]
    dh = min(abs(u - j) for j in js)
    if u <= js[0] or u >= js[-1]:            # an edge block: the same in every tile (sd0, and course c ~ 3 - c)
        key = hh(sd0, min(c, 3 - c), 7.0)
        edge = True
    else:
        k = sum(1 for j in js if j < u)
        key = hh(sd, c, k)
        edge = False
    return min(dv, dh), key, edge


def chip(u, v, sd, sd0):
    """worn, chipped block edges: the joint distance wobbles (tile_field: the same on every edge)"""
    f = lambda s: (lambda a, b: 0.06 * fbm(Vector((a * 2.2 + s, b * 2.2, s * 0.7)), 2))
    return tile_field(u, v, f(sd), f(sd0), True, 23.0)


def r_s3_blocks(u, v, sd, sd0):
    dj, key, _ = block_at(u, v, sd, sd0)
    dj = max(0.0, dj + chip(u, v, sd, sd0))
    face = -0.012 - 0.035 * key                  # some blocks sit back a little
    round_top = 0.012 * smooth01(dj / 0.45)      # weathered: the faces round off toward their edges
    return JOINT_D + (face + round_top - JOINT_D) * smooth01(dj / BEVEL) ** 0.8


# ---------------------------------------------------------------- interior relief per zone (+ toward the climber)
def roots(u, v, sd):
    """roots crawling over the rock: thick sinuous ridges (iso-lines of a stretched noise), only in places"""
    n = noise.noise(Vector((u * 0.45 + sd, v * 0.28, sd * 0.29)))
    r = 1.0 - smooth01(abs(n) / 0.09)
    keep = smooth01((noise.noise(Vector((u * 0.3 + sd * 1.3, v * 0.3, 4.4))) + 0.05) / 0.25)
    return r * keep


def r_s1(u, v, sd):          # jungle floor: rounded boulders pressed together, earth in the seams, roots over them
    p = Vector((u * 0.6 + sd, v * 0.6, sd * 0.37))
    d, _ = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.5)
    dome = smooth01((d[1] - d[0]) / 0.45) ** 0.5
    return 0.14 * dome - 0.13 + 0.025 * fbm(Vector((u * 0.9, v * 0.9, sd + 2.0)), 2)


def r_s2(u, v, sd):          # huge boulders: big domes, deep cracks, moss cushions in the cracks
    p = Vector((u * 0.42 + sd, v * 0.42, sd * 0.51))
    d, _ = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.2)
    e = d[1] - d[0]
    dome = smooth01(e / 0.85) ** 0.55
    crack = 1.0 - smooth01(e / 0.16)
    cushion = 0.035 * crack * smooth01((noise.noise(Vector((u * 0.8 + sd, v * 0.8, 5.5))) + 0.3) / 0.4)
    return -0.12 + 0.15 * dome - 0.06 * crack + cushion + 0.02 * fbm(Vector((u * 0.8, v * 0.8, sd + 6.0)), 2)


def r_s4(u, v, sd):          # canopy rock: rounded vertical flutes, soft bulges
    w = 0.35 * noise.noise(Vector((u * 0.35 + sd, v * 0.15, 2.1)))
    n = noise.noise(Vector(((u + w) * 0.75 + sd, v * 0.12, 1.3)))
    flute = smooth01(abs(n) * 1.7) ** 0.7
    bulge = fbm(Vector((u * 0.6 + sd, v * 0.35, sd * 0.43)), 2, 2.0, 0.45)
    return -0.12 + 0.12 * flute + 0.025 * bulge


def r_s5(u, v, sd):          # sunny rock: stepped slabs (each step a little shelf for the grass)
    warp = 0.30 * fbm(Vector((u * 0.28 + sd, v * 0.3, sd)), 2)
    x = v * 0.95 + warp
    saw = 1.0 - (x - math.floor(x))                # each step: a short face out, then a shelf leaning back (faces up)
    step = smooth01(saw / 0.82) - smooth01((saw - 0.82) / 0.18)
    p = Vector((u * 0.55 + sd, v * 0.4, sd * 0.61))
    d, _ = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.5)
    crack = 1.0 - smooth01((d[1] - d[0]) / 0.30)
    return -0.09 + 0.09 * step - 0.05 * crack + 0.02 * fbm(Vector((u * 1.2, v * 1.2, sd + 3.0)), 2)


# ---------------------------------------------------------------- colour per zone (sRGB in, linear out)
# cfn(d, nz, m1, m2, u, v, sd, sd0): d height, nz up-facing (0 at the edges), m1/m2 soft masks 0..1
MOSS_DK, MOSS_LT = (0.27, 0.50, 0.10), (0.56, 0.76, 0.16)        # bright jungle moss
MOSS_DAMP = (0.20, 0.38, 0.12)


def moss_col(m):
    return mix3(MOSS_DK, MOSS_LT, m)


def c_s1(d, nz, m1, m2, u, v, sd, sd0):
    k = smooth01((d - LO) / (HI - LO) * 1.25)
    rock = mix3((0.36, 0.32, 0.27), (0.63, 0.58, 0.50), k)
    rock = mix3(rock, (0.70, 0.64, 0.54), 0.35 * m2)
    earth = 1.0 - smooth01((d + 0.092) / 0.04)                        # the seams: dark jungle earth
    rock = mix3(rock, (0.28, 0.19, 0.12), 0.85 * earth)
    rt = roots(u, v, sd) * inner_weight(u, v, 0.6)
    rock = mix3(rock, mix3((0.36, 0.25, 0.16), (0.56, 0.42, 0.28), smooth01(nz * 2 + 0.5)), 0.9 * rt)
    moss = smooth01((nz + 0.04) / 0.25) * smooth01((m1 - 0.38) / 0.12) + 0.6 * earth * smooth01((m2 - 0.6) / 0.12)
    return mix3(rock, moss_col(m2), 0.9 * min(1.0, moss))


def c_s2(d, nz, m1, m2, u, v, sd, sd0):
    k = smooth01((d - LO) / (HI - LO) * 1.2)
    rock = mix3((0.30, 0.31, 0.32), (0.66, 0.66, 0.64), k)
    rock = mix3(rock, (0.72, 0.71, 0.68), 0.25 * m2)
    deep = 1.0 - smooth01((d + 0.118) / 0.035)                        # the cracks: moss grows thick in there
    moss = 0.95 * deep * smooth01((m2 - 0.3) / 0.2) + smooth01((nz - 0.12) / 0.25) * smooth01((m1 - 0.45) / 0.12)
    moss += 0.6 * smooth01((m1 - 0.8) / 0.08)                         # some boulders carry a whole moss cap
    col = mix3(rock, moss_col(0.3 + 0.7 * m2), min(0.95, moss))
    return mix3(col, (0.16, 0.20, 0.12), 0.5 * deep * (1 - min(1.0, moss)))


def c_s3(d, nz, m1, m2, u, v, sd, sd0):
    dj, key, edge = block_at(u, v, sd, sd0)
    stone = mix3((0.44, 0.43, 0.38), (0.68, 0.64, 0.54), key)
    stone = mix3(stone, (0.40, 0.44, 0.36), 0.5 * smooth01((key - 0.75) / 0.1))   # a few green-stained blocks
    stone = mix3(stone, (0.55, 0.56, 0.52), 0.4 * m2)                 # grey weathering
    k = smooth01((d - JOINT_D) / 0.08)
    joint = 1.0 - k
    stone = mix3((0.22, 0.22, 0.17), stone, 0.25 + 0.75 * k)
    moss = 0.9 * joint * smooth01((m1 - 0.25) / 0.2)                  # mossy joints
    moss += smooth01((nz - 0.08) / 0.25) * 0.8                        # block tops
    moss += 0.85 * smooth01((m1 - 0.66) / 0.1) * smooth01((m2 - 0.3) / 0.3)   # overgrown patches
    return mix3(stone, moss_col(0.2 + 0.6 * m2), min(0.95, moss))


def c_s4(d, nz, m1, m2, u, v, sd, sd0):
    k = smooth01((d - LO) / (HI - LO) * 1.3)
    rock = mix3((0.32, 0.35, 0.33), (0.56, 0.58, 0.54), k)            # damp, cool
    groove = 1.0 - k
    moss = smooth01((m1 - 0.45) / 0.2) * (0.5 + 0.5 * k) + 0.4 * smooth01((nz - 0.05) / 0.25)
    col = mix3(rock, mix3(MOSS_DAMP, (0.46, 0.66, 0.20), m2 * k), min(0.92, moss))
    return mix3(col, (0.12, 0.16, 0.12), 0.55 * groove ** 2)


def c_s5(d, nz, m1, m2, u, v, sd, sd0):
    k = smooth01((d - LO) / (HI - LO) * 1.3)
    rock = mix3((0.52, 0.47, 0.39), (0.80, 0.74, 0.62), k)            # warm, sunlit
    rock = mix3(rock, (0.84, 0.80, 0.70), 0.3 * m2)
    crack = 1.0 - smooth01((d + 0.10) / 0.05)
    rock = mix3(rock, (0.30, 0.26, 0.20), 0.7 * crack)
    grass = smooth01((nz - 0.03) / 0.15) * smooth01((m1 - 0.30) / 0.18) + 0.5 * crack * smooth01((m2 - 0.55) / 0.2)
    gcol = mix3((0.42, 0.62, 0.16), (0.70, 0.80, 0.26), m2)
    gcol = mix3(gcol, (0.80, 0.76, 0.42), 0.4 * smooth01((m1 - 0.75) / 0.1))   # dry tips
    return mix3(rock, gcol, min(0.95, grass))


SECTIONS = {
    #       relief, colour, roughness, seed base, detail maps
    "S1": (r_s1, c_s1, 0.86, 11.0, "J1"),
    "S2": (r_s2, c_s2, 0.84, 28.0, "J2"),
    "S3": (None, c_s3, 0.82, 45.0, "J3"),
    "S4": (r_s4, c_s4, 0.80, 62.0, "J4"),
    "S5": (r_s5, c_s5, 0.84, 79.0, "J5"),
}
ORIENTED = {"S3", "S4", "S5"}     # an up: turn these 0 or 180 only (all: mirror is fine)
BLUR = {"S3": 0.04}               # (S3's joints sit on grid lines that every detail level keeps: keep them sharp)


def s3_noise(u, v, sd):
    return 0.012 * fbm(Vector((u * 1.1 + sd, v * 1.1, sd * 0.3)), 2)


_OFF = {}


def edge_offset(key):
    """Every tile corner shows the edge field's corner value: pick the edge field (its noise offset) whose
    corner value is the zone's median relief and whose surroundings are calm."""
    if key in _OFF:
        return _OFF[key]
    relief, _, _, sd0, _ = SECTIONS[key]
    if relief is None:
        relief = s3_noise
    ori = key in ORIENTED
    fe = lambda a, b: relief(a, b, sd0)
    vals = sorted(fe(-2 + 4 * i / 15, 4 * j / 15) for i in range(16) for j in range(16))
    med = vals[len(vals) // 2]
    spread = vals[int(len(vals) * 0.9)] - vals[int(len(vals) * 0.1)] + 1e-9
    best = None
    for k in range(40):
        off = 17.0 + 2.9 * k
        cs = []
        for dist in (0.0, 0.25, 0.5):
            y = dist * dist / EDGE_W
            c = 0.5 * (fe(off - 2, y + 31.0) + fe(off + 2, y + 31.0))
            if ori:
                c = 0.5 * (c + 0.5 * (fe(y + off, 0.0) + fe(y + off, TILE)))
            cs.append(c)
        score = abs(cs[0] - med) + 0.5 * (abs(cs[1] - med) + abs(cs[2] - med))
        if best is None or score < best[0]:
            best = (score, off)
    _OFF[key] = best[1]
    print("EDGE_OFFSET", key, round(best[1], 2), "corner off median by %.1f%% of the spread" % (100 * best[0] / 2 / spread))
    return best[1]


def height_fn(key, sd):
    relief, _, _, sd0, _ = SECTIONS[key]
    ori = key in ORIENTED
    off = edge_offset(key)
    if key == "S3":
        def h3(u, v):
            n = tile_field(u, v, lambda a, b: s3_noise(a, b, sd), lambda a, b: s3_noise(a, b, sd0), ori, off)
            return soft_clip(r_s3_blocks(u, v, sd, sd0) + n, LO, HI)
        return h3

    def h(u, v):
        d = tile_field(u, v, lambda a, b: relief(a, b, sd), lambda a, b: relief(a, b, sd0), ori, off)
        return soft_clip(BASE + d, LO, HI)
    return h


MASK_SCALE = {"S4": ((0.55, 0.30), (0.9, 0.5)), "S5": ((0.6, 0.6), (0.9, 0.9))}


def mask_fns(key, sd):
    sd0 = SECTIONS[key][3]
    ori = key in ORIENTED
    (a1, b1), (a2, b2) = MASK_SCALE.get(key, ((0.55, 0.55), (0.85, 0.85)))

    def m(su, sv, off):
        def raw(seed):     # two octaves: nothing finer than ~0.5 m
            return lambda u, v: 0.5 + 0.5 * fbm(Vector((u * su + seed + off, v * sv, seed * 0.7 + off)), 2)
        return lambda u, v: tile_field(u, v, raw(sd), raw(sd0), ori, edge_offset(key))
    return m(a1, b1, 1.7), m(a2, b2, 5.9)


# ---------------------------------------------------------------- mesh
BLUR_M = 0.125              # colours blurred this much (gaussian sigma, m) inside a tile, so the game's coarse
BLUR_EDGE = 0.375           # levels show what the full grid shows; no blur on the edges (fading in over this)
AO_R = 0.35                 # baked cavity light: hollows darker, bulges a little lighter, vs a 0.35 m blur of the relief
AO = {"S1": 6.0, "S2": 8.0, "S3": 3.0, "S4": 6.0, "S5": 5.0}


def blur_grid(C, sigma):
    r = max(1, int(math.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    P = np.pad(C, ((r, r), (0, 0), (0, 0)), mode='reflect')
    C = sum(k[t] * P[t:t + C.shape[0]] for t in range(2 * r + 1))
    P = np.pad(C, ((0, 0), (r, r), (0, 0)), mode='reflect')
    return sum(k[t] * P[:, t:t + C.shape[1]] for t in range(2 * r + 1))


def build_tile(name, key, hfn, cfn, sd, material, n=N):
    m1f, m2f = mask_fns(key, sd)
    sd0 = SECTIONS[key][3]
    cell = TILE / n
    e = 0.02
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid, nrm, col = [], {}, {}
    for j in range(n + 1):
        row = []
        v = j * cell
        for i in range(n + 1):
            u = -TILE / 2 + i * cell
            d = hfn(u, v)
            dx = 0.0 if i in (0, n) else (hfn(u + e, v) - hfn(u - e, v)) / (2 * e)
            dz = 0.0 if j in (0, n) else (hfn(u, v + e) - hfn(u, v - e)) / (2 * e)
            vert = bm.verts.new((u, -d, v))
            nv = Vector((-dx, -1.0, -dz)).normalized()          # surface y = -d(u, v): faces -Y
            nrm[vert] = nv
            col[vert] = cfn(d, nv.z * inner_weight(u, v), m1f(u, v), m2f(u, v), u, v, sd, sd0)
            row.append(vert)
        grid.append(row)
    C = np.array([[col[grid[j][i]] for i in range(n + 1)] for j in range(n + 1)], np.float64)
    D = np.array([[-grid[j][i].co.y for i in range(n + 1)] for j in range(n + 1)], np.float64)
    cav = blur_grid(D[..., None], AO_R / cell)[..., 0] - D          # + in hollows, - on bulges (metres)
    ao = np.clip(1.0 - AO.get(key, 6.0) * cav, 0.5, 1.18)
    STATS.setdefault(key, []).append((np.array([-vv.co.y for vv in bm.verts]), C.reshape(-1, 3)))
    Cb = blur_grid(C, BLUR.get(key, BLUR_M) / cell)
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = -TILE / 2 + i * cell, j * cell
            w = smooth01(min(u + TILE / 2, TILE / 2 - u, v, TILE - v) / BLUR_EDGE)
            f = 1.0 + (ao[j, i] - 1.0) * w                           # baked cavity light, none on the edges
            col[grid[j][i]] = tuple((C[j, i] * (1 - w) + Cb[j, i] * w) * f)
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for lp in f.loops:
                co = lp.vert.co
                lp[uvl].uv = ((co.x + TILE / 2) / climb_detail.REPEAT_M, co.z / climb_detail.REPEAT_M)
    bm.verts.index_update()
    verts = list(bm.verts)
    normals = [nrm[vv] for vv in verts]
    colours = [srgb(col[vv]) + (1.0,) for vv in verts]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for k, c in enumerate(colours):
        ca.data[k].color = c
    me.normals_split_custom_set_from_vertices(normals)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def detail_images(dkey, tag):
    """the zone's grain + normal pair, saved as WebP and loaded back (the exporter then ships those bytes as they are)"""
    G, Nm, stats = climb_detail.make(dkey, TEX_RES)
    out = []
    for kind, arr in (("grain", G), ("normal", Nm)):
        if kind == "grain":
            c = np.where(arr <= 0.0031308, arr * 12.92, 1.055 * np.power(arr, 1 / 2.4) - 0.055)   # stored as sRGB
            rgba = np.dstack([c, c, c, np.ones_like(c)])
        else:                                 # 2 x 2 box down to 256, renormalised
            v = arr * 2 - 1
            v = v.reshape(TEX_RES // 2, 2, TEX_RES // 2, 2, 3).mean((1, 3))
            v /= np.linalg.norm(v, axis=-1, keepdims=True)
            rgba = np.dstack([v * 0.5 + 0.5, np.ones(v.shape[:2], np.float32)])
        name = f"T_{tag}_{'Grain' if kind == 'grain' else 'Normal'}"
        im = bpy.data.images.new(name + "_gen", rgba.shape[1], rgba.shape[0], alpha=False)
        im.pixels.foreach_set(rgba.astype(np.float32).ravel())
        path = os.path.join(TEXDIR, name + ".webp")
        im.filepath_raw = path
        im.file_format = 'WEBP'
        im.save(filepath=path, quality=TEX_Q[kind])
        bpy.data.images.remove(im)
        ld = bpy.data.images.load(path)
        ld.name = name
        ld.colorspace_settings.name = "sRGB" if kind == "grain" else "Non-Color"
        ld.pack()
        out.append(ld)
    stats["bytes"] = [os.path.getsize(os.path.join(TEXDIR, i.name + ".webp")) for i in out]
    return out[0], out[1], stats


def vc_material(name, rough, spec=0.5, tex=None, double=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    if tex:                                   # grain x vertex colour; normal map from the same heights
        gi, ni, stats = tex
        tg = nt.nodes.new("ShaderNodeTexImage")
        tg.image = gi
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(tg.outputs["Color"], mix.inputs[6])
        nt.links.new(ca.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = ni
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = 1.0
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
        m["grainMean"] = stats["grain_mean_linear"]
    else:
        nt.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    m.use_backface_culling = not double
    m.diffuse_color = (0.6, 0.6, 0.6, 1.0)
    return m


TEXSTATS = {}
STATS = {}


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    files = {}
    for k, (key, (relief, cfn, rough, base_seed, dkey)) in enumerate(SECTIONS.items()):
        tex = detail_images(dkey, f"Climb2Wall_{key}")
        TEXSTATS[key] = tex[2]
        mat = vc_material(f"M_ClimbWall_{key}", rough, spec=0.35, tex=tex)
        objs = []
        for vi, var in enumerate(VARIANTS):
            sd = base_seed + 3.7 * vi
            objs.append(build_tile(f"SM_ClimbWall_{key}_{var}", key, height_fn(key, sd), cfn, sd, mat))
        files[f"climb2-wall-{key.lower()}.glb"] = objs
    report = {}
    for fname, objs in files.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=OUT.rstrip("/\\") + "/" + fname, export_format='GLB', use_selection=True,
                                  export_yup=True, export_apply=True, export_materials='EXPORT', export_extras=True,
                                  export_image_format='AUTO',
                                  export_cameras=False, export_lights=False, export_vertex_color='MATERIAL',
                                  export_normals=True)
        tris = 0
        for o in objs:
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
        report[fname] = {"tris_per_tile": tris // len(objs), "bytes": os.path.getsize(OUT.rstrip("/\\") + "/" + fname)}
    for k, (fname, objs) in enumerate(files.items()):     # a display layout for the .blend
        for i, o in enumerate(objs):
            o.location = ((i - 1.5) * 4.0, 0.0, k * 4.0)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("CLIMB2_WALL", report)
    print("CLIMB2_TEX", {k: {kk: v[kk] for kk in ("grain_mean_linear", "bytes")} for k, v in TEXSTATS.items()})
    for key, L in STATS.items():
        D = np.concatenate([a for a, _ in L]); C = np.concatenate([b for _, b in L])
        green = (C[:, 1] > C[:, 0] * 1.25) & (C[:, 1] > C[:, 2] * 1.6)
        print("COVER", key, "d p10/50/90", np.round(np.percentile(D, [10, 50, 90]), 3), "green %.0f%%" % (100 * green.mean()), "mean", np.round(C.mean(0), 3))
    print("S3_COURSES", {var: courses(45.0 + 3.7 * i) for i, var in enumerate(VARIANTS)})


main()
