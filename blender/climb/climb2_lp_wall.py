"""Jungle Climb v173 LOW-POLY wall tiles (B3). Same files, names and tile contract as before:

  blender -b --factory-startup -P climb2_lp_wall.py -- <models_out_dir> [<blend_out>]

climb2-wall-s1..s5.glb, each with SM_ClimbWall_S<k>_A..D: a 4 x 4 m welded 33 x 33 grid (x -2..2, z 0..4 in Blender, the
face toward -Y = GLB +Z), the relief behind the face plane (-0.15 .. +0.02 m), so climb.js reads it with tileGrid and
rebuilds it on its placed grid as before. Tiles are never mirrored or turned; any edge meets any other.

The look (plan, "v173 LOW-POLY REDO"): chunky stacked blocks and terraces. Every block is a plane (a small random tilt
gives each its own facet), boundaries on the 12.5 cm grid lines, so drawn flat-shaded each block is one or a few big
facets. Colours are solid palette colours per block (no painted light or AO; the game lights them): rock tones, lime
#8fd14f on the up-facing steps (moss / grass slabs), zone 2 has a little stepped water cascade in one variant.
Material M_ClimbWall_S<k>: vertex colour, roughness 0.9, extras lowpoly true.

How the edges meet: every zone shares its course lines (horizontal, 25-100 cm apart, periodic over 4 m, one course
straddling the top/bottom seam). The seam course is one zone pattern (periodic in x). In the other courses, a 0.5 m
strip either side of the left/right seam is one zone pattern too; only the middle of a tile is its own.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
import zlib

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""

TILE, N = 4.0, 32
CELL = TILE / N
LO, HI = -0.15, 0.02
BW = 0.5                                   # the shared strip each side of the left/right seam
EPS = 1e-4
VARIANTS = "ABCD"


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


LIME = hexc("8fd14f")
LIME2 = hexc("7cc142")
WATER, FOAM = hexc("4fc3f7"), hexc("f4f4f0")
ZONES = {
    "S1": dict(seed=11, pal=["8d7a66", "82694f", "9a7f63", "a8957e"], ch=(0.25, 0.375, 0.5), bw=(0.5, 1.25), d=(-0.11, -0.01),
               tilt=0.07, shape="block", moss=0.22),
    "S2": dict(seed=23, pal=["9a9a96", "8b8c88", "a9a8a2", "92918b"], ch=(0.625, 0.75, 1.0), bw=(0.75, 1.5), d=(-0.06, 0.0),
               tilt=0.03, shape="boulder", moss=1.0),
    "S3": dict(seed=37, pal=["a8957e", "9c8a73", "b3a289", "a39079"], ch=(0.5,), bw=(0.75, 1.5), d=(-0.06, -0.02),
               tilt=0.015, shape="ashlar", moss=0.6),
    "S4": dict(seed=41, pal=["7f8fa6", "71819a", "8c9bb0", "7a8aa2"], ch=(0.375, 0.5, 0.75), bw=(0.75, 1.5), d=(-0.10, -0.01),
               tilt=0.05, shape="slab", moss=0.55),
    "S5": dict(seed=53, pal=["d9b57c", "cfa66b", "e2c28d", "d3ad74"], ch=(0.5, 0.75), bw=(0.75, 1.75), d=(-0.12, 0.0),
               tilt=0.02, shape="strata", moss=0.35),
}


def rng_for(*key):
    """a generator from a key (the same in every run: no Python string hashing)"""
    return random.Random(zlib.crc32(repr(tuple(round(k, 4) if isinstance(k, float) else k for k in key)).encode()))


def snap(x):
    return round(x / CELL) * CELL


# ---------------------------------------------------------------- the zone's courses and blocks
def course_lines(z):
    """course boundaries in [0, 4), the seam course spans lines[-1] - 4 .. lines[0]"""
    r = random.Random(z["seed"] * 7 + 1)
    hs, tot = [], 0.0
    while tot < TILE - 1e-6:
        h = r.choice(z["ch"])
        if tot + h > TILE - min(z["ch"]) + 1e-6 and abs(tot + h - TILE) > 1e-6:
            h = TILE - tot
        hs.append(h)
        tot += h
    off = snap(hs[0] * 0.5) if hs[0] >= 2 * CELL else CELL         # the first course straddles the seam
    lines, v = [], -off
    for h in hs[:-1]:
        v += h
        lines.append(round(v, 6))
    lines = [l for l in lines if 0 < l < TILE]
    return sorted(lines)


def partition(r, x0, x1, wr):
    """block boundaries from x0 to x1 (both included), on the grid, widths in wr"""
    xs = [x0]
    while xs[-1] < x1 - 1e-6:
        w = snap(r.uniform(*wr))
        nx = xs[-1] + max(w, 2 * CELL)
        if x1 - nx < 2 * CELL:
            nx = x1
        xs.append(min(nx, x1))
    return xs


class Zone:
    def __init__(self, key):
        self.key = key
        self.z = ZONES[key]
        self.lines = course_lines(self.z)
        r = random.Random(self.z["seed"] * 13 + 5)
        self.seam_x = partition(r, -2.0, 2.0, self.z["bw"])          # periodic: the last block runs on into the first
        self.strip = {}

    def course(self, v):
        """(course id, its bottom, its top) for v (any v: the seam course wraps)"""
        vv = v % TILE
        L = self.lines
        if vv < L[0] or vv >= L[-1]:
            lo = L[-1] - TILE
            return ("seam", lo, L[0])
        for a, b in zip(L, L[1:]):
            if a <= vv < b:
                return (L.index(a), a, b)

    def strip_x(self, c):
        if c not in self.strip:
            r = random.Random(self.z["seed"] * 101 + c * 17)
            self.strip[c] = partition(r, -BW, BW, (self.z["bw"][0] * 0.5, max(self.z["bw"][0] * 0.5, BW)))
        return self.strip[c]


def block_at(Z, u, v, sd):
    """the block under (u, v): (key, x coordinate frame value, x0, x1, y value, y0, y1)"""
    pu, pv = u + EPS, v + EPS
    c, b0, b1 = Z.course(pv)
    yv = pv % TILE
    if c == "seam":
        yv = yv if yv < TILE / 2 else yv - TILE
        xw = ((pu + 2) % TILE) - 2                                    # periodic in x
        xs = Z.seam_x
        for i in range(len(xs) - 1):
            if xs[i] <= xw < xs[i + 1]:
                return ("seam", i), xw, xs[i], xs[i + 1], yv, b0, b1
        return ("seam", len(xs) - 2), xw, xs[-2], xs[-1], yv, b0, b1
    w = ((pu + 2 + BW) % TILE) - BW
    if -BW <= w < BW:                                                 # the shared strip round the left/right seam
        xs = Z.strip_x(c)
        for i in range(len(xs) - 1):
            if xs[i] <= w < xs[i + 1]:
                return ("strip", c, i), w, xs[i], xs[i + 1], yv, b0, b1
    r = random.Random(int(sd * 1000) + c * 7919)
    xs = partition(r, -2 + BW, 2 - BW, Z.z["bw"])
    x = min(max(pu, xs[0]), xs[-1] - 1e-9)
    for i in range(len(xs) - 1):
        if xs[i] <= x < xs[i + 1]:
            return ("in", sd, c, i), pu, xs[i], xs[i + 1], yv, b0, b1
    return ("in", sd, c, len(xs) - 2), pu, xs[-2], xs[-1], yv, b0, b1


def block_props(Z, key, ci, b0):
    """depth, tilts, tone, moss for a block (from its key: shared blocks get the same)"""
    z = Z.z
    r = rng_for(z["seed"], *[k for k in key])
    d0 = r.uniform(*z["d"])
    a, b = r.uniform(-z["tilt"], z["tilt"]), r.uniform(-z["tilt"], z["tilt"])
    if z["shape"] in ("slab", "strata"):       # terraces: each course leans out to its top, the next one starts set back
        pass                                    # (an up-facing step on every course line; see field)
    if z["shape"] == "ashlar":
        a, b = r.uniform(-0.01, 0.01), r.uniform(-0.015, 0.0)
    tone = r.randrange(len(z["pal"]))
    moss = r.random() < z["moss"]
    return d0, a, b, tone, moss, r.random()


def field(Z, u, v, sd, variant):
    """depth and (tone or special colour) at a grid point"""
    key, x, x0, x1, y, y0, y1 = block_at(Z, u, v, sd)
    c = key[1] if key[0] == "strip" else (key[2] if key[0] == "in" else "seam")
    d0, a, b, tone, moss, rnd = block_props(Z, key, c, y0)
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    if key[0] == "seam":                                              # (the seam course's y frame: around 0)
        yc = (y0 + y1) / 2 if y0 >= 0 else (y0 + y1) / 2
    d = d0 + a * (x - xc) + b * (y - yc)
    if Z.z["shape"] == "strata":
        d = -0.115 + 0.10 * (y - y0) / (y1 - y0) + 0.25 * (d0 + 0.06) * 0.2 + a * (x - xc)
    if Z.z["shape"] == "slab":
        d = -0.12 + 0.11 * (y - y0) / (y1 - y0) + 0.04 * (x - xc) + 0.3 * (d0 + 0.05)
    kind = "rock"
    sh = Z.z["shape"]
    if sh == "boulder":                                               # a low-poly boulder: a flat front and four sloped facets
        hw, hh = (x1 - x0) / 2, (y1 - y0) / 2
        q = max(abs(x - xc) / hw, abs(y - yc) / hh)
        d -= 0.14 * max(0.0, q - 0.45) / 0.55
    if sh == "ashlar":                                                # cut stone: a groove round every block
        on = abs(x - x0) < 1e-6 or abs(y - y0) < 1e-6
        if on:
            d -= 0.045
    if variant == "D" and Z.key == "S2" and key[0] == "in" and 0.375 - 1e-6 <= u <= 0.875 + 1e-6:
        d = -0.14 + 0.05 * (y - y0) / max(y1 - y0, 1e-6) - 0.0 * x   # a stepped cascade: each step's water leans out at the top
        kind = "water" if (y - y0) < (y1 - y0) - CELL - 1e-6 else "foam"
    if moss and kind == "rock" and sh in ("block", "ashlar") and (y1 - y) < 2.5 * CELL:
        kind = "cap"                                                  # a lime slab along the block's top (moss / grass)
    if moss and kind == "rock" and sh == "ashlar" and (y1 - y) < 5.5 * CELL and int(rnd * 97 + round((x - x0) / CELL) * 7) % 5 == 0:
        kind = "cap"                                                  # (overgrown: a few strands hang lower)
    return max(LO, min(HI, d)), tone, moss, kind


# ---------------------------------------------------------------- the tile
def build_tile(Z, name, sd, variant, mat):
    n = N + 1
    us = [-2 + i * CELL for i in range(-1, n + 1)]                     # one ring past the edges (for the up-facing test)
    vs = [j * CELL for j in range(-1, n + 1)]
    D = np.zeros((len(vs), len(us)))
    T = np.zeros((len(vs), len(us)), int)
    M = np.zeros((len(vs), len(us)), bool)
    K = np.empty((len(vs), len(us)), object)
    for j, v in enumerate(vs):
        for i, u in enumerate(us):
            D[j, i], T[j, i], M[j, i], K[j, i] = field(Z, u, v, sd, variant)
    # the cell above a point faces up when the surface steps back as it rises: lime there (moss / grass on the step)
    up = (D[1:, :] - D[:-1, :]) / CELL                                   # d(depth)/dv between rows j and j+1
    upf = np.zeros_like(D, bool)
    stepped = up < -0.45                                                 # (> ~24 deg up-facing)
    upf[:-1] |= stepped
    upf[1:] |= stepped
    pal = [hexc(h) for h in Z.z["pal"]]
    bm = bmesh.new()
    grid = []
    cols = {}
    for j in range(1, n + 1):
        row = []
        for i in range(1, n + 1):
            u, v = us[i], vs[j]
            vt = bm.verts.new((u, -D[j, i], v))
            k = K[j, i]
            if k == "water":
                c = WATER
            elif k == "foam":
                c = FOAM
            elif k == "cap":
                c = LIME if ((i % N) * 3 + j % N) % 9 else LIME2
            elif upf[j, i] and (M[j, i] or Z.z["shape"] in ("boulder",)):
                c = LIME if (i % N + j % N) % 7 else LIME2
            else:
                c = pal[T[j, i]]
            cols[vt] = c
            row.append(vt)
        grid.append(row)
    for j in range(n - 1):
        for i in range(n - 1):
            a, b, c_, d_ = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            # split each quad on the diagonal that follows the surface (flatter facets on block corners)
            if abs(D[j + 1, i + 1] - D[j + 2, i + 2]) <= abs(D[j + 1, i + 2] - D[j + 2, i + 1]):
                bm.faces.new((a, b, c_))
                bm.faces.new((a, c_, d_))
            else:
                bm.faces.new((a, b, d_))
                bm.faces.new((b, c_, d_))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    order = list(bm.verts)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True                  # (welded: climb.js reads a 33 x 33 grid; the game draws it flat-shaded)
    uv = me.uv_layers.new(name="UVMap")                                 # (the tile's face: 0..1 over 4 m)
    for li, lp in enumerate(me.loops):
        co = me.vertices[lp.vertex_index].co
        uv.data[li].uv = ((co.x + 2) / 4, co.z / 4)
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for idx, vt in enumerate(order):
        c = cols[vt]
        ca.data[idx].color = (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def lp_material(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.3
    m["lowpoly"] = True
    return m


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rep = {}
    for k, key in enumerate(ZONES):
        Z = Zone(key)
        mat = lp_material(f"M_ClimbWall_{key}")
        objs = []
        for vi, var in enumerate(VARIANTS):
            sd = ZONES[key]["seed"] + 3.7 * (vi + 1)
            ob = build_tile(Z, f"SM_ClimbWall_{key}_{var}", sd, var, mat)
            objs.append(ob)
        for o in bpy.data.objects:
            o.select_set(o in objs)
        f = f"climb2-wall-{key.lower()}.glb"
        bpy.ops.export_scene.gltf(filepath=OUT.rstrip("/\\") + "/" + f, export_format='GLB', use_selection=True,
                                  export_yup=True, export_apply=True, export_materials='EXPORT', export_extras=True,
                                  export_cameras=False, export_lights=False, export_vertex_color='MATERIAL',
                                  export_normals=True)
        rep[f] = {"tris_per_tile": len(objs[0].data.polygons), "bytes": os.path.getsize(OUT.rstrip("/\\") + "/" + f),
                  "courses": len(Z.lines) + 1}
        for i, o in enumerate(objs):                                     # the .blend: the four side by side, zones stacked
            o.location = (i * 4.4, 0, k * 4.4)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("CLIMB2_LP_WALL", rep)


main()
