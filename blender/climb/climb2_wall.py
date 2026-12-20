"""Jungle Climb wall tiles (B3, climb2): 4 variants per zone, vertex-coloured moss, smooth.

  blender -b --factory-startup -P climb2_wall.py -- <models_out_dir> [<blend_out>] [<tex_work_dir>]

Writes climb2-wall-s1.glb .. climb2-wall-s5.glb, each with nodes SM_ClimbWall_S<k>_A .. _D (all at the origin; the same
node and material names as climb-wall-s*.glb, so climb.js reads them as it reads those). No ice: every zone is rock.
  S1 jungle floor (ref8): warm ochre plates fractured on the diagonal, dark cracks, a little moss
  S2 huge boulders (ref5): long rounded warm-grey domes, thick moss caps hanging down their fronts
  S3 overgrown old stone (ref6): olive-tan blocks in courses (no symbols), thick moss along the course joints
  S4 misty canopy (ref7): dark wet slate plates, diagonal shelves, moss on every shelf
  S5 sunny rock (ref9 lip): stepped warm brown slabs, grass on every step
Each zone's four tiles share one material M_ClimbWall_S<k> carrying the zone's detail pair from climb_detail.py
(J1..J5): a greyscale grain (baseColorTexture, multiplies the vertex colours) and a normal map from the same heights,
WebP (grain 512 px, normal 256 px), REPEAT, one repeat per 2 m (the tiles' own UVs: x/2, z/2). grainMean (linear) is in
the material's extras: multiply the colour by 1/grainMean to keep the brightness.

Tile contract (the same as climb-wall):
  plane x in [-2, 2], z in [0, 4] (GLB: XY plane, +Y up), face toward Blender -Y (GLB +Z), origin bottom centre, a
  welded 33 x 33 grid (2048 triangles). Any tile's right edge runs on into any tile's left edge (height, slope and
  colour), any top into any bottom: place the four variants in any order, NEVER mirrored or turned (climb2: the
  moss tops and the light from above are baked in, and mirrored seams made symmetric shapes). Relief BEHIND the face
  plane: -0.15 m .. +0.02 m.
  S3: its blocks are 1 m courses (4 a tile) and every joint lies on a 0.5 m grid line, so all three of the game's
  detail levels keep them; its tile edges are joints (top/bottom) and blocks shared with the neighbour (sides).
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
ONLY = set(argv[3].split(",")) if len(argv) > 3 else set()    # build only these zones (S1,S2..): parallel runs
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


def split(rock, moss, amt):
    """a zone colour: rock, moss and how much moss (0..1). The toon bake uses only the amount (where the moss is)"""
    return rock, moss, max(0.0, min(1.0, amt))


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


# ---------------------------------------------------------------- the edge machinery (climb2: seamless, never mirrored)
# Each edge band shows one field that runs ON across the seam: the left band samples it at X = +d, the right band at
# X = -d (d = distance from the edge), so a tile's right edge flows into any tile's left edge with the same height and
# slope; top and bottom bands the same with Y. Along an edge the field is made periodic (it fades into its own copy one
# tile on over the last EDGE_P metres), so the corners match too. No mirror, no reflected copy: no symmetric shapes
# where tiles meet. The game places the four variants in any order, never mirrored or turned.
EDGE_P = 1.0


def _periodic(F, t):
    b = smooth01((t - (TILE - EDGE_P)) / EDGE_P)
    return F(t) if b <= 0.0 else (1.0 - b) * F(t) + b * F(t - TILE)


def tile_field(u, v, f_inner, f_edge, oriented=True, off=17.0):
    h = TILE / 2
    dists = (u + h, h - u, v, TILE - v)
    s = [smooth01(d / EDGE_W) for d in dists]
    inner = s[0] * s[1] * s[2] * s[3]
    if inner >= 1.0 - 1e-9:
        return f_inner(u, v)
    num = wsum = 0.0
    for k, (d, sk) in enumerate(zip(dists, s)):
        w = 1.0 - sk
        if w <= 0.0:
            continue
        if k < 2:                                       # left (X = +d) / right (X = -d) band, periodic up the edge
            X = d if k == 0 else -d
            e = _periodic(lambda t: f_edge(off + X, t), v)
        else:                                           # bottom (Y = +d) / top (Y = -d) band, periodic across
            Y = d if k == 2 else -d
            e = _periodic(lambda t: f_edge(off + 41.0 + t, 29.0 + Y), u + h)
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
    dv = min(abs(v - c * COURSE), abs((c + 1) * COURSE - v))     # (abs: past an edge the joint is still the nearest)
    js = courses(sd)[c]
    dh = min(abs(u - j) for j in js + [-TILE / 2 - EDGE_HALF[c], TILE / 2 + EDGE_HALF[c]])   # (+ the neighbours' joints)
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
    f = lambda s: (lambda a, b: 0.03 * fbm(Vector((a * 1.6 + s, b * 1.6, s * 0.7)), 2))
    return tile_field(u, v, f(sd), f(sd0), True, 23.0)


def r_s3_blocks(u, v, sd, sd0):
    dj, key, _ = block_at(u, v, sd, sd0)
    dj = max(0.0, dj + chip(u, v, sd, sd0) * smooth01(min(v, TILE - v) / 0.12))   # (the top / bottom joints exact)
    face = -0.012 - 0.035 * key                  # some blocks sit back a little
    round_top = 0.012 * smooth01(dj / 0.45)      # weathered: the faces round off toward their edges
    return JOINT_D + (face + round_top - JOINT_D) * smooth01(dj / BEVEL) ** 0.8


# ---------------------------------------------------------------- interior relief per zone (+ toward the climber)
# (matched to the lead's ChatGPT refs, 18 Dec: ref8 zone 1, ref5 zone 2, ref6 zone 3, ref7 zone 4, ref9 summit rock)
def facets(u, v, sd, sx, sy, ang, crackw, tilt, lo, hi, convex=0.02):
    """fractured rock plates: each voronoi cell a flat plate with its own height and tilt, dark cracks between
    (the cracks go to `lo`, so the plates meet without steps); ang turns the fracture grain (diagonal shelves)"""
    ca, sa = math.cos(ang), math.sin(ang)
    x, y = u * ca - v * sa, u * sa + v * ca
    p = Vector((x * sx + sd, y * sy, sd * 0.37))
    d, pts = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.0)
    c = pts[0]
    a1, a2, a3 = hh(c.x, c.y, c.z, 1.0), hh(c.x, c.y, c.z, 2.0), hh(c.x, c.y, c.z, 3.0)
    loc = p - c
    plate = lo + (hi - lo) * (0.55 + 0.45 * a1) + tilt * ((a2 - 0.5) * loc.x + (a3 - 0.15) * loc.y)
    e = d[1] - d[0]
    plate += convex * smooth01(e / 0.5)
    crack = 1.0 - smooth01(e / crackw)
    return plate * (1 - crack) + lo * crack, crack, a1


def r_s1(u, v, sd):          # jungle floor (ref8): big warm plates, fractured on the diagonal, dark cracks
    h, _, _ = facets(u, v, sd, 0.62, 0.48, 0.55, 0.12, 0.09, -0.135, -0.005, convex=0.035)
    return h


def _s2_cell(u, v, sd):
    """zone 2's boulder at (u, v): its rounded inset t (0 at the gap .. 1 inside) and its centre's height vc (m)"""
    ca, sa = math.cos(0.3), math.sin(0.3)
    x, y = u * ca - v * sa, u * sa + v * ca
    p = Vector((x * 0.66 + sd, y * 0.74, sd * 0.51))
    d, pts = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.0)
    e = d[1] - d[0]
    t = max(0.0, min(1.0, e / 0.55, (0.84 - d[0]) / 0.42))      # (the far corners pulled in: round pebbles, not polygons)
    fx, fy = (pts[0].x - sd) / 0.66, pts[0].y / 0.74
    return t, -fx * sa + fy * ca, e


def r_s2(u, v, sd):          # huge boulders (toon2 / ref5): big round bulges, deep gaps between (the outline pass draws them)
    t, _, _ = _s2_cell(u, v, sd)
    dome = math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2)) ** 0.8
    return -0.155 + 0.17 * dome


def s2_cap(u, v, sd):
    """zone 2's moss cap: a thick band along each boulder's upper outline (a hat), fading out down the sides (toon2)"""
    t, vc, e = _s2_cell(u, v, sd)
    return smooth01((0.72 - t) / 0.12) * smooth01((v - vc + 0.06) / 0.22) * smooth01(t / 0.08)


def r_s4(u, v, sd):          # misty canopy (ref7): dark slate plates, diagonal shelves, each plate's top a moss shelf
    h, _, _ = facets(u, v, sd, 0.5, 0.42, -0.55, 0.16, 0.07, -0.13, 0.0)   # (cracks 0.3 m wide: no zig-zag on the grid)
    return h


def r_s5(u, v, sd):          # sunny rock (toon2 panel 5): pale angular sandstone blocks, a step out between them
    h, _, _ = facets(u, v, sd, 0.72, 0.62, 0.25, 0.11, 0.10, -0.135, -0.01, convex=0.03)
    return h


# ---------------------------------------------------------------- colour per zone (sRGB in, linear out)
# cfn(d, nz, m1, m2, u, v, sd, sd0): d height, nz up-facing (0 at the edges), m1/m2 soft masks 0..1
MOSS_DK, MOSS_LT = (0.36, 0.56, 0.10), (0.66, 0.80, 0.18)        # bright yellow-green jungle moss (the refs)
MOSS_DAMP = (0.18, 0.36, 0.12)


def moss_col(m):
    return mix3(MOSS_DK, MOSS_LT, m)


def c_s1(d, nz, m1, m2, u, v, sd, sd0):    # ref8: warm brown-grey plates, dark earth in the cracks, a little crisp moss
    k = smooth01((d + 0.12) / 0.12)
    rock = mix3((0.32, 0.22, 0.13), (0.66, 0.50, 0.32), k)
    rock = mix3(rock, (0.52, 0.46, 0.38), 0.25 * m2)                    # grey-brown patches
    crack = 1.0 - smooth01((d + 0.112) / 0.035)
    rock = mix3(rock, (0.19, 0.12, 0.07), 0.9 * crack)                  # dark earth in the cracks
    moss = crack * smooth01((m1 - 0.58) / 0.07) + smooth01((nz - 0.16) / 0.07) * smooth01((m1 - 0.66) / 0.07)
    return split(rock, moss_col(0.35 + 0.5 * m2), min(0.95, moss))


def c_s2(d, nz, m1, m2, u, v, sd, sd0):    # ref5: mid-dark warm grey granite, near-black cracks, crisp moss on the top edges
    k = smooth01((d + 0.13) / 0.12)
    rock = mix3((0.25, 0.20, 0.15), (0.55, 0.47, 0.36), k)
    rock = mix3(rock, (0.52, 0.42, 0.29), 0.4 * m2)                    # warm ochre tint in places
    deep = 1.0 - smooth01((d + 0.112) / 0.035)
    rock = mix3(rock, (0.06, 0.09, 0.05), 0.92 * deep)                  # deep, near black-green cracks
    thr = 0.09 - 0.07 * smooth01((m2 - 0.45) / 0.1)                     # the moss edge hangs lower in fringes
    cap = smooth01((nz - thr) / 0.05) * smooth01((m1 - 0.22) / 0.07)    # crisp: thick moss on each boulder's top
    crackmoss = deep * smooth01((m1 - 0.45) / 0.07)
    return split(rock, moss_col(0.35 + 0.6 * m1), min(1.0, cap + 0.85 * crackmoss))


def joint_dir(u, v, sd):
    """1 where the nearest joint is a horizontal one (the course joints: thick moss there in ref6), 0 vertical"""
    c = min(3, max(0, int(v // COURSE)))
    dv = min(abs(v - c * COURSE), abs((c + 1) * COURSE - v))
    dh = min(abs(u - j) for j in courses(sd)[c] + [-TILE / 2 - EDGE_HALF[c], TILE / 2 + EDGE_HALF[c]])
    return 1.0 if dv <= dh else 0.0


def c_s3(d, nz, m1, m2, u, v, sd, sd0):    # ref6: stone blocks, each its own tone, dark joints, crisp moss along the courses
    dj, key, edge = block_at(u, v, sd, sd0)
    k2 = (key * 7.31) % 1.0
    stone = mix3((0.36, 0.34, 0.26), (0.72, 0.67, 0.51), key)
    stone = mix3(stone, (0.48, 0.52, 0.38) if k2 < 0.5 else (0.70, 0.56, 0.42), 0.45 * abs(k2 - 0.5) * 2)   # greener / warmer
    stone = mix3(stone, (0.52, 0.54, 0.44), 0.25 * m2)
    k = smooth01((d - JOINT_D) / 0.07)
    stone = mix3((0.07, 0.09, 0.05), stone, 0.15 + 0.85 * k)                  # dark joints
    hz = joint_dir(u, v, sd) if not edge else 1.0
    band = smooth01((0.075 - (d - JOINT_D)) / 0.02)                          # the joint and its worn edges
    moss = band * (hz * smooth01((m1 - 0.2) / 0.07) + (1 - hz) * smooth01((m1 - 0.55) / 0.07))
    moss += smooth01((nz - 0.10) / 0.07) * smooth01((m1 - 0.3) / 0.07)      # the course tops
    moss += smooth01((m1 - 0.78) / 0.05) * smooth01((m2 - 0.5) / 0.05)      # a few overgrown blocks
    return split(stone, moss_col(0.25 + 0.6 * m2), min(1.0, moss))


def c_s4(d, nz, m1, m2, u, v, sd, sd0):    # ref7: dark wet rock, thick deep-green moss on every shelf and crack
    k = smooth01((d + 0.12) / 0.12)
    rock = mix3((0.11, 0.13, 0.13), (0.32, 0.34, 0.33), k)
    crack = 1.0 - smooth01((d + 0.112) / 0.035)
    rock = mix3(rock, (0.04, 0.06, 0.05), 0.8 * crack)
    moss = smooth01((nz - 0.03) / 0.07) * smooth01((m1 - 0.2) / 0.07) + crack * smooth01((m2 - 0.35) / 0.07)
    moss += smooth01((m1 - 0.7) / 0.05)
    return split(rock, mix3((0.16, 0.36, 0.08), (0.44, 0.66, 0.14), m2), min(1.0, moss))


def c_s5(d, nz, m1, m2, u, v, sd, sd0):    # ref9 lip rock: warm brown, grass and moss on every step
    k = smooth01((d - LO) / (HI - LO) * 1.3)
    rock = mix3((0.50, 0.39, 0.28), (0.78, 0.66, 0.50), k)
    rock = mix3(rock, (0.70, 0.64, 0.56), 0.3 * m2)
    crack = 1.0 - smooth01((d + 0.10) / 0.05)
    rock = mix3(rock, (0.28, 0.21, 0.14), 0.7 * crack)
    grass = smooth01((nz - 0.05) / 0.05) * smooth01((m1 - 0.30) / 0.05) + 0.5 * crack * smooth01((m2 - 0.55) / 0.2)
    gcol = mix3((0.42, 0.62, 0.14), (0.70, 0.82, 0.24), m2)
    return split(rock, gcol, min(0.95, grass))


SECTIONS = {
    #       relief, colour, roughness, seed base, detail maps
    "S1": (r_s1, c_s1, 0.86, 11.0, "J1"),
    "S2": (r_s2, c_s2, 0.84, 28.0, "J2"),
    "S3": (None, c_s3, 0.84, 45.0, "J3"),
    "S4": (r_s4, c_s4, 0.58, 62.0, "J4"),    # wet: a little gloss
    "S5": (r_s5, c_s5, 0.84, 79.0, "J5"),
}
ORIENTED = {"S1", "S2", "S3", "S4", "S5"}   # every zone has an up now (moss on the tops, light from above baked in):
                                            # the game mirrors tiles left-right only (no quarter turn, no up-down flip)
BLUR = {"S3": 0.04, "S2": 0.09, "S4": 0.09, "S1": 0.09}   # (crisp moss edges: the refs)               # (S3's joints sit on grid lines that every detail level keeps: keep them sharp)


def s3_noise(u, v, sd):
    return 0.003 * fbm(Vector((u * 1.1 + sd, v * 1.1, sd * 0.3)), 2)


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
        cs = [0.5 * (fe(off + x, 0.0) + fe(off + 41.0, 29.0 + x)) for x in (0.0, 0.25, -0.25, 0.5, -0.5)]
        score = abs(cs[0] - med) + 0.25 * sum(abs(c - med) for c in cs[1:])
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


MASK_SCALE = {"S2": ((0.55, 0.55), (1.6, 0.35)), "S4": ((0.6, 0.6), (0.9, 0.5)), "S5": ((0.6, 0.6), (0.9, 0.9))}   # (S2 m2: vertical fringes)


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
AO = {"S1": 5.0, "S2": 8.0, "S3": 3.0, "S4": 5.0, "S5": 5.0}
TOPL = {"S1": 0.32, "S2": 0.60, "S3": 0.25, "S4": 0.40, "S5": 0.30}   # baked light from above: up-facing lighter, undersides
TOPL_N = 0.30                                                          # darker (the refs' painted look); full at |n.z| 0.3


def blur_grid(C, sigma):
    r = max(1, int(math.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    P = np.pad(C, ((r, r), (0, 0), (0, 0)), mode='reflect')
    C = sum(k[t] * P[t:t + C.shape[0]] for t in range(2 * r + 1))
    P = np.pad(C, ((0, 0), (r, r), (0, 0)), mode='reflect')
    return sum(k[t] * P[:, t:t + C.shape[1]] for t in range(2 * r + 1))


def build_tile(name, key, hfn, cfn, sd, material, quad=0, n=N):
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
            dx = (hfn(u + e, v) - hfn(u - e, v)) / (2 * e)      # (past an edge the field runs on: the neighbour's slope)
            dz = (hfn(u, v + e) - hfn(u, v - e)) / (2 * e)
            if key == "S3" and j in (0, n):
                dz = 0.0                                         # (S3: a joint's bottom; the block past it is the neighbour's)
            vert = bm.verts.new((u, -d, v))
            nv = Vector((-dx, -1.0, -dz)).normalized()          # surface y = -d(u, v): faces -Y
            nrm[vert] = nv
            lt = 1.0 + TOPL.get(key, 0.0) * max(-1.0, min(1.0, (nv.z - 0.35 * nv.x) / TOPL_N))   # (from above and a little from the left: tiles are never mirrored)   # (n.z: 0 on the top / bottom edges, equal on the side edges)
            col[vert] = (1.0, 1.0, 1.0)                       # (toon: the atlas carries the colour; white so a multiply keeps it)
            row.append(vert)
        grid.append(row)
    C = np.array([[col[grid[j][i]] for i in range(n + 1)] for j in range(n + 1)], np.float64)
    D = np.array([[-grid[j][i].co.y for i in range(n + 1)] for j in range(n + 1)], np.float64)
    cav = blur_grid(D[..., None], AO_R / cell)[..., 0] - D          # + in hollows, - on bulges (metres)
    ao = np.ones_like(cav)                                          # (toon: no baked cavity light in the vertex colour)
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
                lp[uvl].uv = atlas_uv(co.x, co.z, quad)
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


# ---------------------------------------------------------------- the toon atlas (Michal, 18 Dec late: "cartoon with outline")
# One 1024 x 1024 colour picture per zone, a 512 quadrant per variant (A bottom-left, B bottom-right, C top-left, D top-right):
# 496 px of tile (8 mm a texel) + an 8 px gutter of the same fields running on. Flat colours with hard steps: lit / mid /
# shadow from the surface's slope, crevices in shadow, cracks as ink lines, moss as scalloped caps in two greens with a dark
# rim. All of it from the continuous fields the mesh is built from, so it meets the next tile's picture at every edge.
ATLAS, QUAD, GUT = 1024, 512, 8
CONT = QUAD - 2 * GUT
SS = 3                                                        # shaded at 3 x 3 sub-texels, averaged: smooth (anti-aliased) edges
INK = (0.165, 0.137, 0.125)                                   # #2a2320
TOON = {   # lit, mid, shadow (sRGB), from toon2-zones-summit.png
    "S1": ((0.80, 0.52, 0.31), (0.64, 0.38, 0.22), (0.44, 0.25, 0.15)),
    "S2": ((0.72, 0.73, 0.78), (0.55, 0.56, 0.62), (0.37, 0.38, 0.46)),
    "S3": ((0.79, 0.75, 0.50), (0.65, 0.61, 0.39), (0.46, 0.43, 0.27)),
    "S4": ((0.37, 0.43, 0.58), (0.30, 0.35, 0.49), (0.22, 0.26, 0.38)),   # slate blue-grey (#56658a .. #36415e): holds and lines read on it
    "S5": ((0.95, 0.87, 0.66), (0.86, 0.74, 0.53), (0.70, 0.57, 0.39)),
}
GREENS = {"moss": ((0.61, 0.80, 0.24), (0.31, 0.54, 0.16), (0.13, 0.24, 0.08)),     # #9ccc3c, #4f8a2a, rim
          "grass": ((0.62, 0.83, 0.28), (0.33, 0.58, 0.17), (0.15, 0.28, 0.09))}
WET = (0.37, 0.83, 0.90)                                      # zone 4's wet streaks (ref toon2)
TONE = {"S1": (0.16, -0.14), "S2": (0.22, -0.12), "S3": (0.12, -0.10), "S4": (0.02, -0.22), "S5": (0.10, -0.08)}   # lit above, shadow below
INK_Q = {"S1": 0.955, "S2": 0.97, "S3": 0.955, "S4": 0.96, "S5": 0.965}          # the deepest creases get ink
CREV_Q = {"S1": 0.10, "S2": 0.12, "S3": 0.08, "S4": 0.10, "S5": 0.08}            # the lowest ground is in shadow
SCALLOP = {"S5": (44, 16), "S2": (18, 10), "S4": (26, 16)}                   # scallop cells per 4 m (x, y; taller cells: drips); else MOSS_CELLS
MOSS_CELLS, MOSS_K = (20, 20), 0.32
MOSS_T = {"S1": 0.5, "S2": 0.5, "S3": 0.5, "S4": 0.5, "S5": 0.5}   # the moss threshold (higher: less moss)
TOON_MOSS = {"S1": (0.18, 0.55), "S2": (0.40, 0.12), "S3": (0.05, 0.30), "S4": (0.10, 0.30), "S5": (0.14, 0.50)}   # (up-facing from, m1 from)
DRAPE = {"S1": 0.12, "S2": 0.30, "S3": 0.18, "S4": 0.20, "S5": 0.10}   # how far a moss cap hangs down (m)
DEEP_Q = {"S1": 0.025, "S2": 0.035, "S3": 0.02, "S4": 0.025, "S5": 0.02}   # the lowest ground: an ink line too
ZBAKE = {}


def atlas_uv(x, z, quad):
    qx, qy = quad % 2, quad // 2
    return ((qx * QUAD + GUT + (x + TILE / 2) / TILE * CONT) / ATLAS, (qy * QUAD + GUT + z / TILE * CONT) / ATLAS)


def toon_sample(key, sd, hfn, cfn):
    """the fields at half the atlas's resolution (one sample per 2 x 2 texels), 2 samples past the gutter for slopes,
    and DRAPE metres more above (the moss cap hangs down that far from the up-facing tops)"""
    m1f, m2f = mask_fns(key, sd)
    sd0 = SECTIONS[key][3]
    S = QUAD // 2
    hs = 2 * TILE / CONT                                       # sample spacing (m)
    K = int(round(DRAPE[key] / hs))
    U = -TILE / 2 + (2 * np.arange(-2, S + 2) + 1 - GUT) / CONT * TILE
    V = (2 * np.arange(-2, S + 2 + K) + 1 - GUT) / CONT * TILE
    D = np.array([[hfn(u, v) for u in U] for v in V])          # rows v (up), columns u
    dx = (D[1:-1, 2:] - D[1:-1, :-2]) / (2 * hs)
    dz = (D[2:, 1:-1] - D[:-2, 1:-1]) / (2 * hs)
    ln = np.sqrt(dx * dx + 1 + dz * dz)
    lv_all = (-dz / ln) - 0.35 * (-dx / ln)                   # up-facing (and a little to the left): the light
    lv = lv_all[1:S + 1, 1:-1]
    # (the drape shrinks to nothing at the bottom and top edges: past the top is the next tile up, any tile, so a cap
    # may not reach over; at the edge both tiles then see only the shared edge field)
    kv = [int(max(0, min(K, (TILE - v) / hs, v / hs))) for v in V[2:S + 2]]
    lvd = np.array([lv_all[1 + j:2 + j + kv[j], 1:-1].max(0) for j in range(S)])
    Dc = D[2:S + 2, 2:-2]
    box = sum(np.roll(np.roll(D, a, 0), b, 1) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2))[2:S + 2, 2:-2] / 25.0
    Uc, Vc = U[2:-2], V[2:S + 2]
    l0, c0 = TOON_MOSS[key]
    if key == "S2":
        capf = lambda u, v: tile_field(u, v, lambda a, b: s2_cap(a, b, sd), lambda a, b: s2_cap(a, b, sd0), True, edge_offset(key))
    amt = np.zeros((S, S))
    var = np.zeros((S, S))
    for j, v in enumerate(Vc):
        for i, u in enumerate(Uc):
            if key == "S2":                                  # caps over the top of every boulder
                amt[j, i] = capf(u, v) * smooth01((m1f(u, v) - c0) / 0.10)
            else:
                amt[j, i] = smooth01((lvd[j, i] - l0) / 0.08) * smooth01((m1f(u, v) - c0) / 0.10)   # toon moss: caps (toon2)
            var[j, i] = block_at(u, v, sd, sd0)[1] if key == "S3" else 0.0
    return {"d": Dc, "vl": box - Dc, "lv": lv, "amt": amt, "var": var}


def _up(A, nearest=False):
    """half-res samples (centres at texel 2s + 1) -> sub-texel centres ((p + 0.5) / SS): bilinear (or nearest), separable"""
    S = A.shape[0]
    src = 2 * np.arange(S) + 1.0
    dst = (np.arange(2 * S * SS) + 0.5) / SS
    if nearest:
        k = np.clip(np.round((dst - 1) / 2).astype(int), 0, S - 1)
        return A[np.ix_(k, k)]
    B = np.array([np.interp(dst, src, row) for row in A])
    return np.array([np.interp(dst, src, col) for col in B.T]).T


def _scallop(key, sd):
    """round lobes for the moss edge: 1 at a cell's middle, 0 past 0.75 cell; periodic every 4 m (the tile)"""
    ncx, ncy = SCALLOP.get(key, MOSS_CELLS)
    rng = np.random.default_rng(int(sd * 100) % 9973 + 17)
    J = rng.random((ncy, ncx, 2)) * 0.8 + 0.1
    p = (np.arange(QUAD * SS) + 0.5) / SS
    uu = (p - GUT) / CONT                                      # 0..1 across the tile (past it in the gutter)
    X, Y = np.meshgrid(uu * ncx, uu * ncy)
    ix, iy = np.floor(X).astype(int), np.floor(Y).astype(int)
    best = np.full(X.shape, 9.0)
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            gx, gy = ix + ox, iy + oy
            jj = J[gy % ncy, gx % ncx]
            best = np.minimum(best, np.hypot(X - gx - jj[..., 0], (Y - gy - jj[..., 1]) * (ncy / ncx)))   # (round in metres... then
    # stretched: a cell ncx/ncy times taller than wide reads as a drip or a grass tuft)
    return np.clip(1.0 - best / 0.75, 0.0, 1.0)


def _shift(M, k, ax):
    """M moved k texels along an axis, but never across a tile edge (texel GUT or GUT + CONT): past one is the next
    tile, any tile, so there a texel is compared with itself (no rim, no drip band made by the edge)"""
    k = int(round(k * SS))                                     # (k in texels; M in sub-texels)
    R = np.roll(M, k, ax)
    i = np.arange(M.shape[ax])
    j = i - k
    g, c = GUT * SS, CONT * SS
    cross = ((i >= g) != (j >= g)) | ((i < g + c) != (j < g + c)) | (j < 0) | (j >= M.shape[ax])
    cross = cross[:, None] if ax == 0 else cross[None, :]
    return np.where(cross, M, R)


def toon_shade(key, F, th, sd):
    d, vl, lv, amt = _up(F["d"]), _up(F["vl"]), _up(F["lv"]), _up(F["amt"])
    var = _up(F["var"], nearest=(key == "S3"))
    lit, mid, sh = (np.array(c) for c in TOON[key])
    hi, lo = TONE[key]
    tone = np.where(lv > hi, 2, np.where(lv < lo, 0, 1))
    tone = np.where(d < th["crev"], 0, tone)                   # crevices in shadow
    k = np.ones_like(d) if key != "S3" else 0.88 + 0.24 * var   # per-block tone (zone 3)
    C = np.where((tone == 2)[..., None], lit, np.where((tone == 1)[..., None], mid, sh)) * k[..., None]
    if key == "S4":                                            # wet streaks down the slabs: thin cyan lines on the lit rock
        P = (np.arange(QUAD * SS) + 0.5) / SS
        uu = (P - GUT) / CONT
        Xg, Yg = np.meshgrid(uu, uu)
        ph = (Xg * 7 + Yg * 7 + 0.35 * np.sin(Yg * 2 * np.pi * 2)) % 1.0
        seg = np.sin(Yg * 2 * np.pi * 3 + Xg * 2 * np.pi) > 0.45
        streak = (np.abs(ph - 0.5) < 0.010) & seg & (tone >= 1)
        C = np.where(streak[..., None], np.array(WET), C)
    cv = d < th["crev"]                                        # the gaps between rocks: an ink line round them (line work)
    edge = cv & ~(_shift(cv, 3, 0) & _shift(cv, -3, 0) & _shift(cv, 3, 1) & _shift(cv, -3, 1))
    ink = (vl > th["ink"]) | edge
    C = np.where(ink[..., None], np.array(INK), C)
    g_lt, g_dk, g_rim = (np.array(c) for c in GREENS["grass" if key == "S5" else "moss"])
    mm = amt + MOSS_K * (_scallop(key, SECTIONS[key][3]) - 0.5) > MOSS_T[key]   # (one lobe pattern per zone: it runs on over every edge)
    sh = lambda k, ax: _shift(mm, k, ax)
    rim = mm & ~(sh(1.7, 0) & sh(-1.7, 0) & sh(1.7, 1) & sh(-1.7, 1))
    low = mm & ~sh(7, 0)                                       # the moss's lower edge: a darker drip band
    green = np.where(((lv > -0.02) & ~low)[..., None], g_lt, g_dk)
    C = np.where(mm[..., None], green, C)
    C = np.where(rim[..., None], g_rim, C)
    C = C.reshape(QUAD, SS, QUAD, SS, 3).mean((1, 3))        # the sub-texels averaged: edges anti-aliased
    return np.clip(C, 0.0, 1.0)


def zone_atlas(key, fields, tag):
    """the zone's picture: thresholds shared by its four tiles (so every edge meets), four quadrants, saved as WebP"""
    allvl = np.concatenate([F["vl"].ravel() for F, _ in fields])
    alld = np.concatenate([F["d"].ravel() for F, _ in fields])
    th = {"ink": float(np.quantile(allvl, INK_Q[key])), "crev": float(np.quantile(alld, CREV_Q[key])),
          "deep": float(np.quantile(alld, DEEP_Q[key]))}
    A = np.zeros((ATLAS, ATLAS, 4), np.float32)
    A[..., 3] = 1.0
    for q, (F, sd) in enumerate(fields):
        qx, qy = q % 2, q // 2
        A[qy * QUAD:(qy + 1) * QUAD, qx * QUAD:(qx + 1) * QUAD, :3] = toon_shade(key, F, th, sd)
    name = f"T_{tag}_Toon"
    im = bpy.data.images.new(name + "_gen", ATLAS, ATLAS, alpha=False)
    im.colorspace_settings.name = "Non-Color"                 # (the numbers are sRGB already: stored as they are)
    im.pixels.foreach_set(A.ravel())
    path = os.path.join(TEXDIR, name + ".webp")
    im.filepath_raw = path
    im.file_format = 'WEBP'
    for qv in (90, 85, 80, 75, 70):
        im.save(filepath=path, quality=qv)
        if os.path.getsize(path) <= 150 * 1024:
            break
    bpy.data.images.remove(im)
    ld = bpy.data.images.load(path)
    ld.name = name
    ld.colorspace_settings.name = "sRGB"
    ld.pack()
    ZBAKE[key] = {"bytes": os.path.getsize(path), "q": qv, **{k: round(v, 4) for k, v in th.items()}}
    return ld


def vc_material(name, rough, spec=0.5, tex=None, double=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    if tex:                                   # the toon atlas x vertex colour (white)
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
        for k_, v_ in stats.items():
            m[k_] = v_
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
        if ONLY and key not in ONLY:
            continue
        fields = []
        for vi, var in enumerate(VARIANTS):
            sd = base_seed + 3.7 * vi
            fields.append((toon_sample(key, sd, height_fn(key, sd), cfn), sd))
        atlas = zone_atlas(key, fields, f"Climb2Wall_{key}")
        stats = {"grainMean": 1.0, "toon": 1, "atlas": "quadrant per variant: A bottom-left, B bottom-right, C top-left, D top-right"}
        mat = vc_material(f"M_ClimbWall_{key}", 1.0, spec=0.0, tex=(atlas, None, stats))
        objs = []
        for vi, var in enumerate(VARIANTS):
            sd = base_seed + 3.7 * vi
            objs.append(build_tile(f"SM_ClimbWall_{key}_{var}", key, height_fn(key, sd), cfn, sd, mat, quad=vi))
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
    print("CLIMB2_TOON", ZBAKE)
    for key, L in STATS.items():
        D = np.concatenate([a for a, _ in L]); C = np.concatenate([b for _, b in L])
        green = (C[:, 1] > C[:, 0] * 1.25) & (C[:, 1] > C[:, 2] * 1.6)
        print("COVER", key, "d p10/50/90", np.round(np.percentile(D, [10, 50, 90]), 3), "green %.0f%%" % (100 * green.mean()), "mean", np.round(C.mean(0), 3))
    print("S3_COURSES", {var: courses(45.0 + 3.7 * i) for i, var in enumerate(VARIANTS)})


main()
