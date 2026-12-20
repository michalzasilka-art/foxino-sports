"""Mountain Climb wall tiles, real versions (B3): 4 variants per section, vertex-coloured, smooth.

  blender -b --factory-startup -P climb_wall.py -- <models_out_dir> [<blend_out>] [<tex_work_dir>]

Writes climb-wall-s1.glb .. climb-wall-s5.glb, each with nodes SM_ClimbWall_S<k>_A .. _D (all at the origin).
Section 4 (ice): each tile is an opaque core with a see-through ice shell child SM_ClimbWall_S4_<v>_Ice.
Each section's four tiles share one material M_ClimbWall_S<k> (the ice shell: M_ClimbWall_S4_Ice) carrying that section's
tiling detail pair from climb_detail.py: a greyscale grain (baseColorTexture, multiplies the vertex colours) and a normal
map from the same heights, WebP (grain 512 px, normal 256 px), REPEAT, one repeat per 2 m (the tiles' own UVs: x/2, z/2). The grain's mean
(linear) is in the material's extras as grainMean: multiply the colour by 1/grainMean to keep the brightness.

Tile contract (unchanged from the grey kit, one change marked NEW):
  plane x in [-2, 2], z in [0, 4] (GLB: XY plane, +Y up), face toward Blender -Y (GLB +Z), origin bottom centre.
  Every edge carries the SAME symmetric profile with zero slope across it, and the same colours, so tiles fit
  side by side and on top of each other in any order, mirrored, and turned 180 (rock: also 90/270).
  NEW: the relief sits BEHIND the face plane: from -0.15 m to +0.02 m (it used to be +-0.15). Put holds and the
  climber against the plane y=0 (GLB z=0): nothing of the wall comes more than 2 cm out of it, and the holds'
  bases reach 0.16 m back so they never float over a hollow.
"""
import math
import os
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""
TEXDIR = argv[2] if len(argv) > 2 else tempfile.mkdtemp(prefix="climb_tex_")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import climb_detail  # noqa: E402

TEX_RES = 512                                # the grain; the normal map is half that (the 300 KB budget)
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


# ---------------------------------------------------------------- the edge machinery
# A tile = inner part (its own variant noise) blended into a boundary field B near the edges. B is built only from
# the distances to the four edges and one shared 2-D edge field E(along, distance^2), symmetric along the edge,
# from the section's base seed. So B is the same on every edge of every variant, mirror-symmetric across each
# edge (even in the distance), and flat across it: tiles meet without a step, a crease or a colour change.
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
        ph = smooth01(t)                        # flat at both ends: no slope across the perpendicular edges
        y = d * d / EDGE_W
        if oriented and k < 2:                  # vertical edges of a directional section: keep "up" as up
            e = 0.5 * (f_edge(y + off, TILE * ph) + f_edge(y + off, TILE * (1 - ph)))
        else:
            e = 0.5 * (f_edge(TILE * ph - h + off, y + 31.0) + f_edge(TILE * (1 - ph) - h + off, y + 31.0))
        num += w * e
        wsum += w
    bnd = num / wsum                            # corners: the two edge fields meet there the same way in every tile
    return (inner * f_inner(u, v) if inner > 0 else 0.0) + (1.0 - inner) * bnd


def inner_weight(u, v):
    h = TILE / 2
    out = 1.0
    for d in (u + h, h - u, v, TILE - v):
        out *= smooth01(d / EDGE_W)
    return out


BASE = -0.05                # the plain wall behind the plane
SECT_BASE = {"S4": 0.0}     # the ice face sits ON the plane (ice axes plant 1 cm into it)


# ---------------------------------------------------------------- interior relief per section (+ toward the climber)
def r_s1(u, v, sd):          # forest rock: big rounded boulders pressed together
    p = Vector((u * 0.55 + sd, v * 0.55, sd * 0.37))
    d, _ = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.5)
    dome = smooth01((d[1] - d[0]) / 0.60) ** 0.8           # high in the middle of a cell, low in the seams
    return 0.12 * dome - 0.07 + 0.03 * fbm(Vector((u * 0.9, v * 0.9, sd + 2.0)), 2)


def r_s2(u, v, sd):          # grey wall: flat slabs split by cracks
    p = Vector((u * 0.62 + sd, v * 0.48, sd * 0.51))
    d, _ = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.5)
    crack = 1.0 - smooth01((d[1] - d[0]) / 0.32)
    return 0.05 + 0.03 * fbm(p * 1.2, 2) - 0.10 * crack


# (T2 207: the game draws far rows on every 2nd / 4th grid line, so nothing in the relief or the colours is finer than
#  ~0.4 m any more: the coarse levels then look like the full grid. The fine grain comes from the game's detail maps.)
def r_s3(u, v, sd):          # overhang: layered strata, each band a small roof
    warp = 0.35 * fbm(Vector((u * 0.3 + sd, v * 0.3, sd)), 2)
    x = v * 1.25 + warp
    saw = x - math.floor(x)
    band = smooth01(saw / 0.74) - smooth01((saw - 0.74) / 0.26)
    return -0.08 + 0.10 * band + 0.025 * fbm(Vector((u * 1.3, v * 1.3, sd + 3.0)), 2)


ICE_GROOVE = -0.06           # the bottom of the grooves between the ice columns


def r_s4(u, v, sd):          # ice: vertical columns (frozen flows) split by grooves, with soft bulges
    w = 0.30 * noise.noise(Vector((u * 0.35 + sd, v * 0.12, 2.1)))
    n = noise.noise(Vector(((u + w) * 0.85 + sd, v * 0.10, 1.3)))
    column = smooth01(abs(n) * 1.8) ** 0.8                     # 0 in a groove, 1 across a column's face
    bulge = fbm(Vector((u * 0.6 + sd, v * 0.30, sd * 0.43)), 2, 2.0, 0.45)
    return ICE_GROOVE + 0.066 * column + 0.012 * bulge       # column faces at the plane: the axes bite there


def r_s5(u, v, sd):          # summit: broken, frost-split rock
    p = Vector((u * 0.6 + sd, v * 0.6, sd * 0.61))
    d, _ = noise.voronoi(p, distance_metric='DISTANCE', exponent=2.5)
    crack = 1.0 - smooth01((d[1] - d[0]) / 0.40)
    return 0.03 + 0.05 * fbm(p * 1.3, 2, 2.0, 0.5) - 0.07 * crack


# ---------------------------------------------------------------- colour per section (sRGB in, linear out)
def c_s1(d, nz, m1, m2):
    base = mix3((0.40, 0.30, 0.22), (0.66, 0.53, 0.39), smooth01((d - LO) / (HI - LO) * 1.25))
    base = mix3(base, (0.78, 0.64, 0.47), 0.4 * m2)
    moss = smooth01((nz + 0.05) / 0.35) * smooth01((m1 - 0.40) / 0.15)
    return mix3(base, mix3((0.26, 0.44, 0.16), (0.46, 0.62, 0.22), m2), 0.92 * moss)


def c_s2(d, nz, m1, m2):
    k = smooth01((d - LO) / (HI - LO) * 1.3)
    base = mix3((0.24, 0.25, 0.28), (0.60, 0.61, 0.63), k)
    base = mix3(base, (0.70, 0.71, 0.72), 0.3 * m2)
    lichen = smooth01((m1 - 0.70) / 0.14) * k
    return mix3(base, (0.78, 0.68, 0.40), 0.40 * lichen)


def c_s3(d, nz, m1, m2):
    k = smooth01((d - LO) / (HI - LO) * 1.2)
    under = smooth01((-nz - 0.1) / 0.4)                     # roofs of the bands face down: darker
    base = mix3((0.34, 0.36, 0.45), (0.52, 0.47, 0.44), m2)
    base = mix3(base, (0.20, 0.21, 0.28), 0.55 * under)
    return mix3((0.18, 0.19, 0.25), base, 0.35 + 0.65 * k)


ICE_CORE_D = -0.09           # the core: a flatter copy of the ice, this far back (stays behind the grooves)
ICE_CORE_K = 0.3


def c_s4_core(d, nz, m1, m2):  # deep blue, darkest behind the grooves
    k = smooth01((d - ICE_CORE_D - ICE_CORE_K * ICE_GROOVE) / (ICE_CORE_K * 0.07))
    return mix3((0.05, 0.14, 0.30), (0.16, 0.34, 0.56), k)


def c_s4_ice(d, nz, m1, m2):   # m1: rime patches, m2: milky vertical streaks
    k = smooth01((d - ICE_GROOVE) / 0.06)                          # 0 deep in a groove, 1 on a column's face
    ice = mix3((0.10, 0.33, 0.62), (0.36, 0.66, 0.88), k)          # deep blue grooves, clear blue faces
    milky = smooth01((m2 - 0.46) / 0.16) * (0.35 + 0.65 * k)
    ice = mix3(ice, (0.76, 0.89, 0.97), 0.85 * milky)
    rime = smooth01((m1 - 0.60) / 0.10) * (0.5 + 0.5 * k) + 0.6 * smooth01((nz - 0.18) / 0.30)
    return mix3(ice, (0.93, 0.97, 1.0), min(1.0, rime))


def c_s5(d, nz, m1, m2):
    k = smooth01((d - LO) / (HI - LO) * 1.25)
    base = mix3((0.26, 0.29, 0.38), (0.52, 0.56, 0.66), k)            # cold blue-grey rock
    snow = smooth01((nz + 0.12) / 0.40) * (0.45 + 0.55 * m1) + 0.55 * smooth01((m1 - 0.50) / 0.25)
    snow *= 0.55 + 0.45 * k                                               # hollows keep some rock showing
    return mix3(base, (0.95, 0.97, 1.0), min(1.0, snow))


SECTIONS = {
    #       relief, colour, roughness, seed base
    "S1": (r_s1, c_s1, 0.86, 11.0),
    "S2": (r_s2, c_s2, 0.80, 28.0),
    "S3": (r_s3, c_s3, 0.78, 45.0),
    "S4": (r_s4, c_s4_core, 0.55, 62.0),
    "S5": (r_s5, c_s5, 0.82, 79.0),
}
ORIENTED = {"S3", "S4"}     # strata and ice flows have an up: turn these 0 or 180 only (all: mirror is fine)
# (the ice core: ICE_CORE_D / ICE_CORE_K above, a flatter copy behind the shell)


_OFF = {}


def edge_offset(key):
    """Every tile corner shows the edge field's corner value, so pick the edge field (its noise offset) whose
    corner value is the section's median relief and whose surroundings are calm: corners then read as plain rock,
    not as a repeated spot."""
    if key in _OFF:
        return _OFF[key]
    relief, _, _, sd0 = SECTIONS[key]
    ori = key in ORIENTED
    fe = lambda a, b: relief(a, b, sd0)
    vals = sorted(fe(-2 + 4 * i / 15, 4 * j / 15) for i in range(16) for j in range(16))
    med = vals[len(vals) // 2]
    spread = vals[int(len(vals) * 0.9)] - vals[int(len(vals) * 0.1)]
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


def height_fn(key, sd, shift=0.0):
    relief, _, _, sd0 = SECTIONS[key]
    ori = key in ORIENTED
    off = edge_offset(key)

    def h(u, v):
        d = tile_field(u, v, lambda a, b: relief(a, b, sd), lambda a, b: relief(a, b, sd0), ori, off)
        return soft_clip(SECT_BASE.get(key, BASE) + shift + d, LO + shift, HI + shift)
    return h


MASK_SCALE = {"S4": ((0.45, 0.45), (1.0, 0.16))}   # ice: round rime patches, long vertical milky streaks


def mask_fns(key, sd):
    sd0 = SECTIONS[key][3]
    ori = key in ORIENTED
    (a1, b1), (a2, b2) = MASK_SCALE.get(key, ((0.55, 0.55), (0.85, 0.85)))

    def m(su, sv, off):
        def raw(seed):     # two octaves: nothing finer than ~0.5 m (see r_s3)
            return lambda u, v: 0.5 + 0.5 * fbm(Vector((u * su + seed + off, v * sv, seed * 0.7 + off)), 2)
        return lambda u, v: tile_field(u, v, raw(sd), raw(sd0), ori, edge_offset(key))
    return m(a1, b1, 1.7), m(a2, b2, 5.9)


# ---------------------------------------------------------------- mesh
BLUR_M = 0.125              # (T2 207) colours blurred this much (gaussian sigma, m) inside a tile, so the game's coarse
BLUR_EDGE = 0.375           # levels show what the full grid shows; no blur on the edges (fading in over this), so the
                            # edge colours, and with them the seams, stay exactly as before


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
            # "up-facing" only counts away from the edges, so colours still meet when a tile is turned
            col[vert] = cfn(d, nv.z * inner_weight(u, v), m1f(u, v), m2f(u, v))
            row.append(vert)
        grid.append(row)
    C = np.array([[col[grid[j][i]] for i in range(n + 1)] for j in range(n + 1)], np.float64)
    Cb = blur_grid(C, BLUR_M / cell)
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = -TILE / 2 + i * cell, j * cell
            w = smooth01(min(u + TILE / 2, TILE / 2 - u, v, TILE - v) / BLUR_EDGE)
            col[grid[j][i]] = tuple(C[j, i] * (1 - w) + Cb[j, i] * w)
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


def detail_images(key):
    """the section's grain + normal pair, saved as WebP and loaded back (the exporter then ships those bytes as they are)"""
    G, Nm, stats = climb_detail.make(key, TEX_RES)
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
        name = f"T_ClimbWall_{key}_{'Grain' if kind == 'grain' else 'Normal'}"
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


def vc_material(name, rough, alpha=1.0, spec=0.5, emit=None, tex=None):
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
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(emit), 1.0)
        b.inputs["Emission Strength"].default_value = 0.12
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = 'BLENDED'
        if hasattr(m, "blend_method"):
            try:
                m.blend_method = 'BLEND'
            except Exception:
                pass
    m.use_backface_culling = True             # one-sided: nobody sees the back of the wall
    m.diffuse_color = (0.6, 0.6, 0.6, alpha)
    return m


TEXSTATS = {}


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    files = {}
    for k, (key, (relief, cfn, rough, base_seed)) in enumerate(SECTIONS.items()):
        tex = detail_images(key)
        TEXSTATS[key] = tex[2]
        mat = vc_material(f"M_ClimbWall_{key}", rough, spec=0.35, tex=tex)
        objs = []
        for vi, var in enumerate(VARIANTS):
            sd = base_seed + 3.7 * vi
            name = f"SM_ClimbWall_{key}_{var}"
            if key == "S4":
                hs = height_fn(key, sd)
                core_h = (lambda f: lambda u, v: ICE_CORE_D + ICE_CORE_K * f(u, v))(hs)
                core = build_tile(name, key, core_h, cfn, sd, mat, n=16)
                ice_mat = bpy.data.materials.get("M_ClimbWall_S4_Ice") or vc_material(
                    "M_ClimbWall_S4_Ice", 0.08, alpha=0.78, spec=0.6, emit=(0.55, 0.80, 1.0), tex=tex)
                shell = build_tile(name + "_Ice", key, height_fn(key, sd), c_s4_ice, sd, ice_mat)
                shell.parent = core
                objs.append(core)
            else:
                objs.append(build_tile(name, key, height_fn(key, sd), cfn, sd, mat))
        files[f"climb-wall-{key.lower()}.glb"] = objs
    report = {}
    for fname, objs in files.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
            for c in o.children:
                c.select_set(True)
        bpy.ops.export_scene.gltf(filepath=OUT.rstrip("/\\") + "/" + fname, export_format='GLB', use_selection=True,
                                  export_yup=True, export_apply=True, export_materials='EXPORT', export_extras=True,
                                  export_image_format='AUTO',
                                  export_cameras=False, export_lights=False, export_vertex_color='MATERIAL',
                                  export_normals=True)
        tris = 0
        for o in objs:
            for x in [o] + list(o.children):
                x.data.calc_loop_triangles()
                tris += len(x.data.loop_triangles)
        report[fname] = {"nodes": [o.name for o in objs], "tris_per_tile": tris // len(objs)}
    # a display layout for the .blend
    for k, (fname, objs) in enumerate(files.items()):
        for i, o in enumerate(objs):
            o.location = ((i - 1.5) * 4.0, 0.0, k * 4.0)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("CLIMB_WALL", report)
    print("CLIMB_TEX", TEXSTATS)


main()
