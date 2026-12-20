"""Jungle Climb v175 "SUNLIT CANYON" wall tiles (B3): big soft sculpted sandstone. Same files, names and tile contract
as v173 (ec3de68):

  blender -b --factory-startup -P climb2_sc_wall.py -- <models_out_dir> [<blend_out>]

climb2-wall-s1..s5.glb, each with SM_ClimbWall_S<k>_A..D: a 4 x 4 m welded 33 x 33 grid (x -2..2, z 0..4 in Blender, the
face toward -Y = GLB +Z), the relief behind the face plane (-0.15 .. +0.02 m, a soft clamp), so climb.js reads it with
tileGrid and rebuilds it on its placed grid; the holds stay on the face plane as before. Tiles are never mirrored or
turned; any edge meets any other edge, of any zone.

The look (plan, "v175 SUNLIT CANYON REDO"): rounded bulges, layered strata (each layer a rounded mass, its underside
tucked in like a lip over the one below), a few overhang lips and cracks. SMOOTH normals. Colour per vertex from the warm
palette (crevice #a8492a, shadow #c8643a, mid #e08a4f, light #f3b277, top-facing highlight #ffd9a6) with a cavity AO
baked from the relief (hollows, cracks, under the lips go dark). Five tints of one sandstone: S1 ochre, S2 terracotta,
S3 orange, S4 rosy peach, S5 pale and dusty.
Material M_ClimbWall_S<k>: vertex colour, roughness 0.9, extras lowpoly true (the lit kit path) and sculpt true (draw
SMOOTH: no flat facets).

How the edges meet: the depth is P(u, v), one field shared by every zone and periodic over 4 m (strata + soft lumps),
plus the zone/variant's own bulges, lips, cracks and flutes, faded in from 0.375 m (the AO reach) to 0.875 m inside each
edge. So the outer 0.375 m of every tile is P alone, and the AO there only ever sees P, on both sides of a seam.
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
R_AO = 3                                     # the AO reach in cells (0.375 m)
BAND, RAMP = R_AO * CELL + 0.06, 0.5                # P alone in the band, the own relief faded in over the ramp
VARIANTS = "ABCD"
TAU = 2 * math.pi


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


GRAD = [hexc("a8492a"), hexc("c8643a"), hexc("e08a4f"), hexc("f3b277"), hexc("ffd9a6")]   # crevice .. highlight
ZONES = {   # tint: (colour to mix toward, how much), bright: an offset on the palette position; the relief's character
    "S1": dict(seed=11, tint=("cf9a45", 0.22), bright=-0.02, bulges=(4, 6), bulge_a=(0.045, 0.075), lips=(0, 1), cracks=(0, 1), flutes=0.0),
    "S2": dict(seed=23, tint=("b9532f", 0.22), bright=-0.03, bulges=(2, 3), bulge_a=(0.03, 0.055), lips=(2, 3), cracks=(0, 1), flutes=0.0),
    "S3": dict(seed=37, tint=("e08a4f", 0.0), bright=0.0, bulges=(3, 4), bulge_a=(0.035, 0.06), lips=(1, 2), cracks=(0, 1), flutes=0.0),
    "S4": dict(seed=41, tint=("e7a08e", 0.26), bright=0.03, bulges=(1, 2), bulge_a=(0.03, 0.05), lips=(0, 1), cracks=(0, 1), flutes=0.0),
    "S5": dict(seed=53, tint=("efcfa3", 0.3), bright=0.05, bulges=(2, 3), bulge_a=(0.03, 0.05), lips=(1, 1), cracks=(0, 1), flutes=0.0, dust=True),
}


# ---------------------------------------------------------------- P: the shared field (periodic over 4 m in u and v)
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


W_LUMP = wave_set(5, 14, 4, 0.030)
W_LUMP2 = wave_set(6, 10, 7, 0.012, ky0=1)
W_COLN = wave_set(7, 10, 6, 0.05)                  # colour breakup (periodic too)


class Strata:
    """layered sandstone: big layers (sum 4 m: periodic in v), each a rounded mass broken into pillows along u (whole
    cycles over 4 m: periodic in u), its bulge low (a lip over the layer below); the lines wander"""
    def __init__(self, seed, layers=None):
        r = random.Random(seed)
        if layers is None:
            layers = []
            while sum(layers) < TILE - 1e-6:
                h = r.choice((0.75, 1.0, 1.25, 1.5))
                if sum(layers) + h > TILE - 0.6:
                    h = TILE - sum(layers)
                layers.append(h)
        self.L = np.array(layers)
        self.B = np.cumsum([0.0] + list(layers))
        self.off = r.uniform(0, TILE)
        self.warp = [(1, 0, r.uniform(0, TAU), 0.14), (2, 0, r.uniform(0, TAU), 0.07), (3, 1, r.uniform(0, TAU), 0.03)]
        self.amp = [(r.choice((1, 2)), r.uniform(0, TAU), r.uniform(0.55, 0.7), r.uniform(0.3, 0.45)) for _ in layers]
        self.pill = [(r.choice((1, 2, 2, 3)), r.uniform(0, TAU)) for _ in layers]
        self.tone = [r.uniform(-0.09, 0.09) for _ in layers]

    def __call__(self, u, v):
        wv = v + self.off + waves(self.warp, u, v)
        x = np.mod(wv, TILE)
        idx = np.clip(np.searchsorted(self.B, x, side="right") - 1, 0, len(self.L) - 1)
        s = (x - self.B[idx]) / self.L[idx]
        sp = np.where(s < 0.3, 0.5 * s / 0.3, 0.5 + 0.5 * (s - 0.3) / 0.7)
        g = np.sin(np.pi * np.clip(sp, 0, 1)) ** 0.65
        amp = np.zeros_like(u)
        for i, (m, ph, a0, a1) in enumerate(self.amp):
            pm, pph = self.pill[i]
            pill = (0.5 + 0.5 * np.cos(TAU * pm * (u + 0.35 * np.sin(TAU * v / TILE + ph)) / TILE + pph)) ** 0.6
            amp = np.where(idx == i, np.clip(a0 + a1 * np.sin(TAU * m * u / TILE + ph), 0.2, 1.0) * (0.3 + 0.7 * pill), amp)
        return g * amp, np.array(self.tone)[idx]


S_COMMON = Strata(3, [1.0, 0.75, 1.25, 1.0])


def relief(st, u, v):
    g, tone = st(u, v)
    return -0.07 + 0.12 * (g - 0.4) + 0.7 * waves(W_LUMP, u, v) + waves(W_LUMP2, u, v), tone


# ---------------------------------------------------------------- the zone / variant's own relief
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mask(u, v):
    e = np.minimum(np.minimum(u + 2, 2 - u), np.minimum(v, TILE - v))
    return sstep(BAND, BAND + RAMP, e)


def own_relief(key, var, u, v):
    z = ZONES[key]
    r = random.Random(z["seed"] * 31 + "ABCD".index(var) * 977)
    d = np.zeros_like(u)
    crack = np.zeros_like(u)
    for _ in range(r.randint(*z["bulges"])):                      # rounded bulges
        cu, cv = r.uniform(-1.0, 1.0), r.uniform(1.0, 3.0)
        ru, rv, a = r.uniform(0.45, 0.85), r.uniform(0.4, 0.75), r.uniform(*z["bulge_a"])
        q = ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2
        d += a * np.exp(-1.6 * q)
    for _ in range(r.randint(*z["lips"])):                        # overhang lips: out sharply, back gently above
        cv, cu, hw = r.uniform(1.1, 2.9), r.uniform(-0.6, 0.6), r.uniform(0.6, 1.1)
        a = r.uniform(0.04, 0.06)
        du = np.exp(-((u - cu) / hw) ** 2)
        cvu = cv + 0.18 * np.sin(TAU * (u - cu) / 2.6 + cv)                  # (a curved lip, soft ends)
        dv = np.where(v < cvu, np.exp(-((cvu - v) / 0.11) ** 2), np.exp(-((v - cvu) / 0.42) ** 2))
        d += a * du * dv
    for _ in range(r.randint(*z["cracks"])):                      # cracks: a long leaning groove
        u0, v0, v1 = r.uniform(-0.8, 0.8), r.uniform(0.9, 1.3), r.uniform(2.7, 3.1)
        sl, ph = r.choice((-1, 1)) * r.uniform(0.25, 0.45), r.uniform(0, TAU)
        t = np.clip((v - v0) / (v1 - v0), 0, 1)
        cu = u0 + sl * (v - v0) + 0.06 * np.sin(TAU * v / 1.3 + ph)
        ends = np.minimum(t, 1 - t)
        dd = np.abs(u - cu)
        k = np.exp(-(dd / 0.1) ** 2) * sstep(0.0, 0.3, ends)
        d -= 0.04 * k
        crack = np.maximum(crack, k)
    if z["flutes"]:                                                # S4: tall rounded flutes
        ph = r.uniform(0, TAU)
        d += z["flutes"] * (np.cos(TAU * u / 0.85 + ph + 0.25 * np.sin(TAU * v / 3.0))) * sstep(0.6, 1.4, v) * sstep(0.6, 1.4, TILE - v)
    d += waves(wave_set(z["seed"] * 7 + "ABCD".index(var), 8, 6, 0.012), u, v)
    return d, crack


def soft(raw):
    mid, half = (LO + HI) / 2, (HI - LO) / 2
    return mid + half * np.tanh((raw - mid) / half)


def field(key, var, u, v):
    """the shared field at the edges, the variant's own strata in the middle (+ its bulges, lips, cracks)"""
    p, pt = relief(S_COMMON, u, v)
    q, qt = relief(Strata(ZONES[key]["seed"] * 101 + "ABCD".index(var) * 13), u, v)
    o, crack = own_relief(key, var, u, v)
    w = mask(u, v)
    return soft(p * (1 - 0.85 * w) + q * 0.85 * w + w * o), pt * (1 - w) + qt * w, crack * w


# ---------------------------------------------------------------- colour: palette position from AO, cavity, facing
def colours(key, D, TONE, CR, uu, vv):
    """D on the extended grid (R_AO + 1 extra cells round the tile); returns colours for the tile's own points"""
    z = ZONES[key]
    E = R_AO + 1
    n = D.shape[0] - 2 * E
    # horizon AO: in 8 directions, the steepest rise within R_AO cells
    ao = np.zeros((n, n))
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
    cav = np.clip(lap / 0.012, 0, 1)                    # (a crease / groove)
    dv = (D[E + 1:E + 1 + n, E:E + n] - D[E - 1:E - 1 + n, E:E + n]) / (2 * CELL)
    du = (D[E:E + n, E + 1:E + 1 + n] - D[E:E + n, E - 1:E - 1 + n]) / (2 * CELL)
    up = np.clip(-dv, -1.5, 1.5)                         # (+: the surface leans back as it rises: faces up)
    out = (core - LO) / (HI - LO)                        # (0 deep .. 1 proud)
    tone = TONE[E:E + n, E:E + n]
    cr = CR[E:E + n, E:E + n]
    cn = waves(W_COLN, uu, vv)                           # (periodic breakup, the same on both sides of a seam)
    t = (0.52 + z["bright"] + 0.48 * np.tanh(1.4 * up) + 0.40 * (out - 0.55) - 2.2 * ao - 0.45 * cav - 0.2 * cr
         + 1.3 * tone + 1.6 * cn)
    t = np.clip(t, 0, 1)
    # palette gradient
    x = t * (len(GRAD) - 1)
    i0 = np.clip(np.floor(x).astype(int), 0, len(GRAD) - 2)
    f = (x - i0)[..., None]
    G = np.array(GRAD)
    C = G[i0] * (1 - f) + G[i0 + 1] * f
    tc, tk = z["tint"]
    if tk:
        C = C * (1 - tk) + hexc(tc) * tk * (0.55 + 0.9 * t[..., None]) / 1.0
    if z.get("dust"):                                     # S5: pale dust settles on what faces up
        dust = np.clip(np.tanh(2.0 * up) * 0.8, 0, 1)[..., None] * 0.3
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
