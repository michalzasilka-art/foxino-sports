"""Jungle Climb v175 "SUNLIT CANYON" wall tiles (B3), the calm pass: big soft sculpted sandstone. Same files, names and
tile contract as v173 (ec3de68):

  blender -b --factory-startup -P climb2_sc_wall.py -- <models_out_dir> [<blend_out>]

climb2-wall-s1..s5.glb, each with SM_ClimbWall_S<k>_A..D: a 4 x 4 m welded 33 x 33 grid (x -2..2, z 0..4 in Blender, the
face toward -Y = GLB +Z), the relief behind the face plane (-0.15 .. +0.02 m, a soft clamp), so climb.js reads it with
tileGrid and rebuilds it on its placed grid; the holds stay on the face plane as before. Tiles are never mirrored or
turned; any edge meets any other edge, of any zone.

The look (lead, after eedfcec: BIG, CALM forms): per tile 2-4 large rounded masses (1.2-3 m), three long strata ledges
running across (a soft rounded lip, a darker recessed band under it, a slightly set-back top), wide smooth stretches
between, at most one soft crack. SMOOTH normals (custom normals from the field). Colour per vertex from the warm palette
(crevice #a8492a, shadow #c8643a, mid #e08a4f, light #f3b277, highlight #ffd9a6), broad and low-contrast: lighter where
the rock faces up, darker undersides, AO only in real recesses. Five tints of one sandstone: S1 ochre, S2 terracotta,
S3 orange, S4 rosy peach, S5 pale and dusty.
Material M_ClimbWall_S<k>: vertex colour, roughness 0.9, extras lowpoly true (the lit kit path) and sculpt true (draw
SMOOTH: no flat facets).

How the edges meet: the depth is P(u, v), one field shared by every zone and periodic over 4 m (the three strata lines,
wandering periodically, + a very broad undulation), plus the zone/variant's own masses, strata strength and crack, faded
in from 0.31 m (the AO reach + 6 cm) to 1.31 m inside each edge. So the outer 0.31 m of every tile is P alone, and the AO
there only ever sees P, on both sides of a seam. The strata lines are the same in every tile: they line up at every
seam, the variants only make them stronger or fainter in the middle.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""

TILE, N = 4.0, 32
CELL = TILE / N
LO, HI = -0.15, 0.02
R_AO = 2                                     # the AO reach in cells (0.25 m)
BAND, RAMP = R_AO * CELL + 0.06, 1.0        # P alone in the band, the own relief faded in over the ramp
VARIANTS = "ABCD"
TAU = 2 * math.pi


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


GRAD = [hexc("a8492a"), hexc("c8643a"), hexc("e08a4f"), hexc("f3b277"), hexc("ffd9a6")]   # crevice .. highlight
ZONES = {   # tint: (colour to mix toward, how much), bright: palette offset; masses: how many, their height; strata: strength
    "S1": dict(seed=11, tint=("cf9a45", 0.22), bright=-0.02, masses=(3, 4), mass_a=(0.06, 0.085), strata=0.9, cracks=(0, 1)),
    "S2": dict(seed=23, tint=("b9532f", 0.22), bright=-0.03, masses=(2, 3), mass_a=(0.05, 0.075), strata=1.25, cracks=(0, 1)),
    "S3": dict(seed=37, tint=("e08a4f", 0.0), bright=0.0, masses=(2, 4), mass_a=(0.055, 0.08), strata=1.0, cracks=(0, 1)),
    "S4": dict(seed=41, tint=("e7a08e", 0.26), bright=0.03, masses=(2, 3), mass_a=(0.06, 0.09), strata=0.8, cracks=(0, 1)),
    "S5": dict(seed=53, tint=("efcfa3", 0.3), bright=0.05, masses=(2, 3), mass_a=(0.05, 0.075), strata=1.1, cracks=(0, 1), dust=True),
}


def wave_set(seed, n, kmax, amp, ky0=0):
    r = random.Random(seed)
    out = []
    while len(out) < n:
        kx, ky = r.randint(-kmax, kmax), r.randint(ky0, kmax)
        if kx == 0 and ky == 0:
            continue
        out.append((kx, ky, r.uniform(0, TAU), amp * r.uniform(0.6, 1.0) / math.hypot(kx, ky)))
    return out


def waves(ws, u, v):
    s = np.zeros_like(u)
    for kx, ky, ph, a in ws:
        s += a * np.sin(TAU * (kx * u + ky * v) / TILE + ph)
    return s


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- P: the shared field (periodic over 4 m in u and v)
LINES = [(0.5, 0.4, 0.1, 2.6, 0.03), (1.8, 1.9, 0.08, 5.0, 0.035), (3.0, 4.1, 0.1, 0.8, 0.03)]   # height, phases, wander
W_BROAD = wave_set(5, 6, 2, 0.014)
W_COLN = wave_set(7, 6, 2, 0.05)                    # colour breakup, broad (periodic too)


def line_v(k, u):
    h, p1, a1, p2, a2 = LINES[k]
    return h + a1 * np.sin(TAU * u / TILE + p1) + a2 * np.sin(TAU * 2 * u / TILE + p2)


def lip(s):
    """a strata ledge across s = v - the line: a rounded nose just under the line, a recessed band under it, the top a
    little set back (it faces up)"""
    return 0.034 * np.exp(-((s + 0.1) / 0.18) ** 2) - 0.03 * np.exp(-((s + 0.42) / 0.17) ** 2)


def strata(u, v):
    """each line's ledge (a list), with the line taken at its nearest period"""
    out = []
    for k in range(len(LINES)):
        lv = line_v(k, u)
        s = np.mod(v - lv + TILE / 2, TILE) - TILE / 2
        out.append(lip(s))
    return out


def mask(u, v):
    e = np.minimum(np.minimum(u + 2, 2 - u), np.minimum(v, TILE - v))
    return sstep(BAND, BAND + RAMP, e) ** 0.7


def own(key, var, u, v, w):
    """the variant's masses, its strata strength along each line, its crack"""
    z = ZONES[key]
    r = random.Random(z["seed"] * 31 + "ABCD".index(var) * 977)
    d = np.zeros_like(u)
    cs = []
    for _ in range(r.randint(*z["masses"])):                      # large rounded masses, apart from each other
        for _t in range(60):
            cu, cv = r.uniform(-0.75, 0.75), r.uniform(1.0, 3.0)
            if all(math.hypot(cu - a, cv - b) > 1.5 for a, b in cs):
                break
        cs.append((cu, cv))
        ru, rv, a = r.uniform(0.95, 1.6), r.uniform(0.75, 1.25), r.uniform(*z["mass_a"]) * 1.0
        rot = r.uniform(-0.5, 0.5)
        x, y = (u - cu) * math.cos(rot) + (v - cv) * math.sin(rot), -(u - cu) * math.sin(rot) + (v - cv) * math.cos(rot)
        rr = np.sqrt((x / ru) ** 2 + (y / rv) ** 2)
        d += a * (1 - sstep(0.2, 1.0, rr)) * (1 + 0.12 * (1 - rr).clip(0, 1))     # (a big pillow: a soft rim, a calm top)
    mods = [0.55 + 0.6 * r.random() + 0.45 * np.sin(TAU * u / r.uniform(3.0, 5.5) + r.uniform(0, TAU)) for _ in LINES]
    crack = np.zeros_like(u)
    for _ in range(r.randint(*z["cracks"])):                      # a long soft leaning crack
        u0, v0, v1 = r.uniform(-0.7, 0.7), r.uniform(1.0, 1.4), r.uniform(2.6, 3.0)
        sl = r.choice((-1, 1)) * r.uniform(0.45, 0.7)
        t = np.clip((v - v0) / (v1 - v0), 0, 1)
        cu = u0 + sl * (v - v0) + 0.05 * np.sin(TAU * v / 1.4 + u0)
        k = np.exp(-(np.abs(u - cu) / 0.14) ** 2) * sstep(0.0, 0.3, np.minimum(t, 1 - t))
        d -= 0.03 * k
        crack = np.maximum(crack, k)
    d += waves(wave_set(z["seed"] * 7 + "ABCD".index(var), 5, 2, 0.012), u, v)
    return d, mods, crack


def soft(raw):
    mid, half = (LO + HI) / 2, (HI - LO) / 2
    return mid + half * np.tanh((raw - mid) / half)


def field(key, var, u, v):
    """P at the edges (base + the three strata ledges + a broad undulation); in the middle the variant's masses and its
    strata strength (the same lines, stronger or fainter)"""
    w = mask(u, v)
    o, mods, crack = own(key, var, u, v, w)
    st = strata(u, v)
    sf = ZONES[key]["strata"]
    d = -0.09 + waves(W_BROAD, u, v)
    for k, sk in enumerate(st):
        d = d + sk * (1 + w * (sf * mods[k] - 1))
    return soft(d + w * o), np.zeros_like(u), crack * w


# ---------------------------------------------------------------- colour: broad, calm, low contrast
def colours(key, D, TONE, CR, uu, vv):
    """D on the extended grid (R_AO + 1 extra cells round the tile); returns colours for the tile's own points"""
    z = ZONES[key]
    E = R_AO + 1
    n = D.shape[0] - 2 * E
    ao = np.zeros((n, n))                                # horizon AO in 8 directions within R_AO cells
    core = D[E:E + n, E:E + n]
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    for dx, dy in dirs:
        best = np.zeros((n, n))
        L = math.hypot(dx, dy) * CELL
        for k in range(1, R_AO + 1):
            sh = D[E + k * dy:E + k * dy + n, E + k * dx:E + k * dx + n]
            best = np.maximum(best, (sh - core) / (k * L))
        ao += np.arctan(best) / (math.pi / 2)
    ao /= len(dirs)
    lap = (D[E + 1:E + 1 + n, E:E + n] + D[E - 1:E - 1 + n, E:E + n] + D[E:E + n, E + 1:E + 1 + n] + D[E:E + n, E - 1:E - 1 + n]) / 4 - core
    cav = np.clip(lap / 0.015, 0, 1)
    dv = (D[E + 1:E + 1 + n, E:E + n] - D[E - 1:E - 1 + n, E:E + n]) / (2 * CELL)
    up = np.clip(-dv, -1.5, 1.5)                         # (+: faces up)
    out = (core - LO) / (HI - LO)                        # (0 deep .. 1 proud)
    cr = CR[E:E + n, E:E + n]
    cn = waves(W_COLN, uu, vv)
    t = (0.54 + z["bright"] + 0.3 * np.tanh(1.3 * up) + 0.3 * (out - 0.45) - 1.5 * np.maximum(ao - 0.03, 0)
         - 0.12 * cav - 0.12 * cr + 0.6 * cn)
    t = np.clip(t, 0.22, 0.9)
    x = t * (len(GRAD) - 1)
    i0 = np.clip(np.floor(x).astype(int), 0, len(GRAD) - 2)
    f = (x - i0)[..., None]
    G = np.array(GRAD)
    C = G[i0] * (1 - f) + G[i0 + 1] * f
    tc, tk = z["tint"]
    if tk:
        C = C * (1 - tk) + hexc(tc) * tk * (0.55 + 0.9 * t[..., None])
    if z.get("dust"):                                     # S5: pale dust settles on what faces up
        dust = np.clip(np.tanh(2.0 * up) * 0.8, 0, 1)[..., None] * 0.25
        C = C * (1 - dust) + hexc("f3dcb8") * dust
    return np.clip(C, 0, 1)


# ---------------------------------------------------------------- the tile
def build_tile(key, var, name, mat):
    E = R_AO + 1
    n = N + 1
    ii = np.arange(-E, n + E)
    uu, vv = np.meshgrid(-2 + ii * CELL, ii * CELL)
    D, TONE, CR = 0.0, 0.0, 0.0                                       # (3 x 3 samples a point: no stair-steps on the grid)
    for ox in (-CELL / 3, 0.0, CELL / 3):
        for oy in (-CELL / 3, 0.0, CELL / 3):
            d_, t_, c_ = field(key, var, uu + ox, vv + oy)
            D, TONE, CR = D + d_ / 9, TONE + t_ / 9, CR + c_ / 9
    C = colours(key, D, TONE, CR, uu[E:E + n, E:E + n], vv[E:E + n, E:E + n])
    Dt = D[E:E + n, E:E + n]
    # normals from the field on both sides of the edge (the same on a seam's two sides: no shading line)
    du = (D[E:E + n, E + 1:E + 1 + n] - D[E:E + n, E - 1:E - 1 + n]) / (2 * CELL)
    dv = (D[E + 1:E + 1 + n, E:E + n] - D[E - 1:E - 1 + n, E:E + n]) / (2 * CELL)
    NR = np.stack([-du, -np.ones_like(du), -dv], -1)
    NR /= np.linalg.norm(NR, axis=-1, keepdims=True)
    bm = bmesh.new()
    grid = [[bm.verts.new((-2 + i * CELL, -Dt[j, i], j * CELL)) for i in range(n)] for j in range(n)]
    order = [grid[j][i] for j in range(n) for i in range(n)]
    for j in range(n - 1):
        for i in range(n - 1):
            a, b, c_, d_ = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            if abs(Dt[j, i] - Dt[j + 1, i + 1]) <= abs(Dt[j, i + 1] - Dt[j + 1, i]):
                bm.faces.new((a, c_, b))
                bm.faces.new((a, d_, c_))
            else:
                bm.faces.new((a, d_, b))
                bm.faces.new((b, d_, c_))
    bm.normal_update()
    flip = [f for f in bm.faces if f.normal.y > 0]
    for f in flip:
        f.normal_flip()
    bm.verts.index_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    uv = me.uv_layers.new(name="UVMap")
    for li, lp in enumerate(me.loops):
        co = me.vertices[lp.vertex_index].co
        uv.data[li].uv = ((co.x + 2) / 4, co.z / 4)
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for k in range(len(me.vertices)):
        j, i = divmod(k, n)
        c = C[j, i]
        ca.data[k].color = (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)
    me.normals_split_custom_set_from_vertices([tuple(NR[divmod(k, n)]) for k in range(len(me.vertices))])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, len(flip), float(Dt.min()), float(Dt.max())


def sc_material(name):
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
    m["sculpt"] = True
    return m


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rep = {}
    for k, key in enumerate(ZONES):
        mat = sc_material(f"M_ClimbWall_{key}")
        objs, rng = [], []
        for var in VARIANTS:
            ob, nflip, dmin, dmax = build_tile(key, var, f"SM_ClimbWall_{key}_{var}", mat)
            objs.append(ob)
            rng.append((round(dmin, 3), round(dmax, 3)))
        for o in bpy.data.objects:
            o.select_set(o in objs)
        f = f"climb2-wall-{key.lower()}.glb"
        path = OUT.rstrip("/\\") + "/" + f
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True,
                                  export_apply=True, export_materials='EXPORT', export_extras=True, export_cameras=False,
                                  export_lights=False, export_vertex_color='MATERIAL', export_normals=True)
        rep[f] = {"tris_per_tile": len(objs[0].data.polygons), "verts": len(objs[0].data.vertices),
                  "bytes": os.path.getsize(path), "depth": rng}
        for i, o in enumerate(objs):
            o.location = (i * 4.4, 0, k * 4.4)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("CLIMB2_SC_WALL", rep)


main()
