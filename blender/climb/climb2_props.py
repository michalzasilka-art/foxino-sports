"""Jungle Climb ledges and summit (B3, climb2). Vertex-coloured, smooth, metres, Z up (GLB +Y up).

  blender -b --factory-startup -P climb2_props.py -- <models_out_dir> [<blend_out>] [<tex_work_dir>]

climb2-ledge.glb   SM_Climb2_Ledge_1 .. _5: one mossy ledge per zone (ledge k tops zone k; 5 = the summit lip), the same
                   contract as SM_Climb_Ledge: 8 m wide (x -4..4), about 1 m deep, 0.4 m thick, top at the origin, the
                   back 0.2 m into the wall (GLB -Z), the front toward the climber (GLB +Z); the ends are flat so ledges
                   chain end to end. Each has a child SM_Climb2_Ledge_<k>_Plants (vines hanging from the lip, flowers on
                   it; double-sided M_Climb2_Leaf). Vines and flowers keep clear of the four lanes (x = -2.7, -0.9,
                   0.9, 2.7 +- 0.45): they sit at x ~ -3.6, -1.8, 0, 1.8, 3.6.
                   Rock material M_Climb2_Ledge: the J2 detail pair (grain 512 + normal 256 WebP, uv = 2 m repeat,
                   grainMean in extras), like the walls.
climb2-summit.glb  SM_Climb2_Summit (grassy plateau, 24 m wide x -12..12, 16 m deep: GLB z 0 .. -16, top near y=0, its
                   front lip rounds down to y=-1.0 at z=+0.6..+0.7 to tuck over the wall's top edge; M_Climb2_Grass with the
                   G detail pair), children SM_Climb2_Summit_Grass (tufts), SM_Climb2_Summit_Flowers, SM_Climb2_Summit_Rocks
                   (mossy boulders at the back corners), and the empty Podium_Spot: the middle of a flat, clear disc
                   (2.6 m radius) for the podium, 6 m back from the lip. The walk from the lip to it is clear too.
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
TEXDIR = argv[2] if len(argv) > 2 else tempfile.mkdtemp(prefix="climb2p_tex_")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import climb_detail  # noqa: E402

LANES = (-2.7, -0.9, 0.9, 2.7)
GAPS = (-3.6, -1.8, 0.0, 1.8, 3.6)


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mix3(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def srgb(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def nz3(x, y, z=0.0):
    return noise.noise(Vector((x, y, z)))


def end_env(x, half, w):
    return smooth01((half - abs(x)) / w)


# ---------------------------------------------------------------- materials
def detail_pair(dkey, tag):
    G, Nm, stats = climb_detail.make(dkey, 512)
    out = []
    for kind, arr in (("grain", G), ("normal", Nm)):
        if kind == "grain":
            c = np.where(arr <= 0.0031308, arr * 12.92, 1.055 * np.power(arr, 1 / 2.4) - 0.055)
            rgba = np.dstack([c, c, c, np.ones_like(c)])
        else:
            v = arr * 2 - 1
            v = v.reshape(256, 2, 256, 2, 3).mean((1, 3))
            v /= np.linalg.norm(v, axis=-1, keepdims=True)
            rgba = np.dstack([v * 0.5 + 0.5, np.ones(v.shape[:2], np.float32)])
        name = f"T_{tag}_{'Grain' if kind == 'grain' else 'Normal'}"
        im = bpy.data.images.new(name + "_gen", rgba.shape[1], rgba.shape[0], alpha=False)
        im.pixels.foreach_set(rgba.astype(np.float32).ravel())
        path = os.path.join(TEXDIR, name + ".webp")
        im.filepath_raw = path
        im.file_format = 'WEBP'
        im.save(filepath=path, quality=70 if kind == "grain" else 80)
        bpy.data.images.remove(im)
        ld = bpy.data.images.load(path)
        ld.name = name
        ld.colorspace_settings.name = "sRGB" if kind == "grain" else "Non-Color"
        ld.pack()
        out.append(ld)
    return out[0], out[1], stats


def vc_mat(name, rough, double=False, tex=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    if tex:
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
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
        m["grainMean"] = stats["grain_mean_linear"]
    else:
        nt.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.35
    m.use_backface_culling = not double
    return m


def box_uv(co, n):
    a = (abs(n.x), abs(n.y), abs(n.z))
    if a[0] >= a[1] and a[0] >= a[2]:
        return (co.y / 2.0, co.z / 2.0)
    if a[1] >= a[2]:
        return (co.x / 2.0, co.z / 2.0)
    return (co.x / 2.0, co.y / 2.0)


def to_object(bm, name, cols, mat, uvfn=None, parent=None, smooth=True):
    """bmesh -> object; cols: {vert: (r, g, b) sRGB}; uvs box-projected by each face's main axis (2 m repeat)"""
    bm.normal_update()
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uvl].uv = box_uv(lp.vert.co, f.normal)
    bm.verts.index_update()
    order = list(bm.verts)
    cl = [cols.get(v, (0.5, 0.5, 0.5)) for v in order]
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(cl):
        ca.data[i].color = (*srgb(c), 1.0)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------- plants (leaves, vines, flowers, grass)
LEAF_DK, LEAF_LT = (0.16, 0.42, 0.10), (0.42, 0.70, 0.18)
FLOWER = {"orange": ((0.98, 0.50, 0.10), (1.0, 0.70, 0.25)), "blue": ((0.25, 0.42, 0.95), (0.50, 0.66, 1.0)),
          "pink": ((0.95, 0.38, 0.55), (1.0, 0.62, 0.72)), "yellow": ((0.98, 0.80, 0.20), (1.0, 0.92, 0.50))}


def leaf(bm, cols, at, out, up, size, rng):
    """a folded leaf: 4 triangles (two halves meeting at a midrib, tipped up a little)"""
    side = up.cross(out).normalized()
    tip = at + up * (size * 1.6) + out * (size * 0.5)
    mid = at + up * (size * 0.8) + out * (size * 0.38)
    l = mid + side * (size * 0.55) - out * (size * 0.08)
    r = mid - side * (size * 0.55) - out * (size * 0.08)
    vs = [bm.verts.new(p) for p in (at, l, mid, r, tip)]
    c = mix3(LEAF_DK, LEAF_LT, rng.random())
    for v in vs:
        cols[v] = c
    cols[vs[0]] = mix3(c, LEAF_DK, 0.5)
    for f in ((0, 2, 1), (0, 3, 2), (1, 2, 4), (2, 3, 4)):
        bm.faces.new([vs[i] for i in f])


def tube(bm, cols, pts, r0, r1, col, sides=4, rot=0.0):
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        b1 = t.cross(a).normalized()
        b2 = t.cross(b1).normalized()
        r = r0 + (r1 - r0) * i / (len(pts) - 1)
        ring = [bm.verts.new(p + (b1 * math.cos(rot + k * 2 * math.pi / sides) + b2 * math.sin(rot + k * 2 * math.pi / sides)) * r) for k in range(sides)]
        for v in ring:
            cols[v] = col
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    return rings


def vine(bm, cols, top, length, out, rng):
    """a hanging vine: a thin stem swaying a little, leaves along it, a few on the way down"""
    n = max(4, int(length / 0.14))
    ph = rng.random() * 6.28
    pts = [top + Vector((0.04 * math.sin(ph + i * 0.9), 0, 0)) + out * (0.012 * i) + Vector((0, 0, -length * i / n)) for i in range(n + 1)]
    tube(bm, cols, pts, 0.012, 0.007, (0.30, 0.36, 0.14), sides=3, rot=rng.random() * 2.1)
    for i in range(1, n + 1):
        p = pts[i]
        o = (out + Vector((rng.uniform(-0.8, 0.8), 0, 0))).normalized()
        dn = Vector((rng.uniform(-0.7, 0.7), -0.2, -0.7)).normalized()      # leaves droop down and out
        leaf(bm, cols, p + o * 0.004, o, dn, rng.uniform(0.045, 0.07), rng)


def flower(bm, cols, at, nrm, size, kind, rng):
    """a flat 5-petal flower facing nrm: centre + 5 petal tips + 5 notches = 10 triangles"""
    c0, c1 = FLOWER[kind]
    a = Vector((1, 0, 0)) if abs(nrm.x) < 0.9 else Vector((0, 1, 0))
    b1 = nrm.cross(a).normalized()
    b2 = nrm.cross(b1).normalized()
    cen = bm.verts.new(at + nrm * (size * 0.25))
    cols[cen] = (1.0, 0.86, 0.30)
    rim = []
    rot = rng.random() * 6.28
    for k in range(10):
        ang = rot + k * math.pi / 5
        rr = size if k % 2 == 0 else size * 0.45
        p = at + (b1 * math.cos(ang) + b2 * math.sin(ang)) * rr + nrm * (0.02 * size if k % 2 == 0 else 0.0)
        v = bm.verts.new(p)
        cols[v] = c1 if k % 2 == 0 else c0
        rim.append(v)
    for k in range(10):
        bm.faces.new((cen, rim[k], rim[(k + 1) % 10]))


def grass_tuft(bm, cols, at, h, rng, dry=0.0):
    """5 blades, one triangle each, leaning out from the middle"""
    a0 = rng.random() * 6.28
    for k in range(5):
        ang = a0 + k * 1.2566 + rng.uniform(-0.3, 0.3)
        lean = Vector((math.cos(ang), math.sin(ang), 0)) * rng.uniform(0.25, 0.6)
        w = Vector((-math.sin(ang), math.cos(ang), 0)) * rng.uniform(0.018, 0.03)
        hh = h * rng.uniform(0.6, 1.0)
        base = at + Vector((math.cos(ang), math.sin(ang), 0)) * 0.02
        tip = base + Vector((0, 0, hh)) + lean * hh
        vs = [bm.verts.new(base - w), bm.verts.new(base + w), bm.verts.new(tip)]
        g = mix3((0.30, 0.52, 0.12), (0.58, 0.76, 0.22), rng.random())
        cols[vs[0]] = cols[vs[1]] = mix3(g, (0.18, 0.34, 0.08), 0.5)
        cols[vs[2]] = mix3(g, (0.82, 0.78, 0.42), dry)
        bm.faces.new(vs)


# ---------------------------------------------------------------- ledges
LEDGE_PROFILE = [(0.20, 0.06), (-0.20, 0.0), (-0.50, -0.005), (-0.72, -0.018), (-0.86, -0.04), (-0.95, -0.08),
                 (-0.99, -0.13), (-0.99, -0.19), (-0.95, -0.25), (-0.87, -0.31), (-0.74, -0.36), (-0.52, -0.39),
                 (-0.20, -0.40), (0.20, -0.40)]
ZONE = {   # rock dark/light, moss amount, grass top?, flower kinds
    1: ((0.36, 0.31, 0.25), (0.62, 0.56, 0.47), 0.55, False, ("orange", "blue")),
    2: ((0.34, 0.35, 0.36), (0.66, 0.66, 0.64), 0.75, False, ("orange", "blue")),
    3: ((0.40, 0.39, 0.34), (0.66, 0.63, 0.54), 0.65, False, ("orange", "pink")),
    4: ((0.30, 0.33, 0.31), (0.54, 0.56, 0.52), 0.85, False, ("blue", "pink")),
    5: ((0.52, 0.47, 0.39), (0.80, 0.74, 0.62), 0.60, True, ("orange", "yellow", "blue")),
}
NX = 56
HALF = 4.0


def ledge_shape(k, x):
    env = end_env(x, HALF, 0.4)
    s = k * 3.1
    lip = 0.13 * env * nz3(x * 0.55 + s, 3.3, 1.1) + 0.04 * env * nz3(x * 1.7 + s, 1.3, 4.1)
    sag = 0.03 * env * nz3(x * 1.1 + s, 7.7, 2.2)
    thick = 1.0 + 0.3 * env * nz3(x * 0.7 + s, 5.5, 8.8)
    return lip, sag, thick


def ledge(k, mat_rock, mat_leaf):
    dk, lt, mossamt, grass, kinds = ZONE[k]
    bm = bmesh.new()
    cols = {}
    stations = []
    for i in range(NX + 1):
        x = -HALF + 2 * HALF * i / NX
        lip, sag, thick = ledge_shape(k, x)
        ring = []
        for j, (y, z) in enumerate(LEDGE_PROFILE):
            front = smooth01((-y - 0.3) / 0.5)
            yy = y + lip * front
            zz = z + sag * front * (1.0 if z > -0.05 else 0.4)
            if z < -0.05:
                zz = -0.05 + (zz + 0.05) * thick
            if z > -0.05 and -0.92 < y < 0.15:              # a moss / grass cushion on the top, rounding over the lip
                zz += 0.035 * smooth01((0.15 - y) / 0.3) * (0.6 + 0.4 * nz3(x * 2.1 + k, y * 2, 3.3))
            v = bm.verts.new((x, yy, zz))
            ring.append(v)
        stations.append(ring)
    m = len(LEDGE_PROFILE)
    for i in range(NX):
        for j in range(m):
            a, b = stations[i][j], stations[i][(j + 1) % m]
            c, d = stations[i + 1][(j + 1) % m], stations[i + 1][j]
            bm.faces.new((a, b, c, d))
    for ring in (stations[0], stations[-1]):
        cap = [bm.verts.new(v.co) for v in ring]
        bm.faces.new(cap)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for v in bm.verts:
        co, n = v.co, v.normal
        rock = mix3(dk, lt, (0.35 + 0.65 * smooth01(n.z * 0.5 + 0.5)) * (0.7 + 0.3 * nz3(co.x * 1.3 + k, co.z * 3, 1.0)))
        under = smooth01((-n.z - 0.5) / 0.4)
        rock = mix3(rock, mix3(dk, (0.18, 0.20, 0.15), 0.5), 0.5 * under)
        patch = 0.5 + 0.5 * nz3(co.x * 0.9 + k * 2.3, co.y * 0.9, 2.2)
        top = smooth01((n.z - 0.35) / 0.35)
        drip = smooth01((n.z + 0.45) / 0.3) * smooth01((patch - (1.0 - mossamt)) / 0.15) * smooth01((co.z + 0.26 + 0.08 * patch) / 0.1)   # moss draping over the lip
        green = min(1.0, top * (0.6 + 0.6 * mossamt) + drip)
        if grass:
            gc = mix3((0.44, 0.64, 0.16), (0.68, 0.80, 0.26), patch)
        else:
            gc = mix3((0.27, 0.50, 0.10), (0.56, 0.76, 0.16), patch)
        cols[v] = mix3(rock, gc, green * 0.95)
    ob = to_object(bm, f"SM_Climb2_Ledge_{k}", cols, mat_rock)
    ob.location = (0, 0, 0)

    # plants: vines from under the lip, flowers on the lip, in the gaps between the lanes
    rng = random.Random(100 + k)
    bp = bmesh.new()
    pc = {}
    for gx in GAPS:
        vx = []
        for s in range(rng.choice((2, 2, 3, 3))):
            x = gx + rng.uniform(-0.26, 0.26)
            if abs(x) > HALF - 0.15 or any(abs(x - q) < 0.12 for q in vx):
                continue
            vx.append(x)
            lip, sag, thick = ledge_shape(k, x)
            nose = Vector((x, -0.99 + lip + rng.uniform(0.03, 0.06), -0.17))
            vine(bp, pc, nose, rng.uniform(0.35, 1.25) * (1.2 if k == 4 else 1.0), Vector((0, -1, 0)), rng)
        placed = []
        for s in range(rng.choice((3, 4))):                   # flowers and a few leaves on the lip top
            x = gx + rng.uniform(-0.34, 0.34)
            if any(abs(x - q) < 0.17 for q in placed):
                continue
            placed.append(x)
            if abs(x) > HALF - 0.2:
                continue
            lip, sag, thick = ledge_shape(k, x)
            y = rng.uniform(-0.82, -0.55) + lip * smooth01((rng.uniform(0.55, 0.82) - 0.3) / 0.5)
            at = Vector((x, y, 0.045 + sag * 0.5 + rng.uniform(0.0, 0.03)))
            flower(bp, pc, at, Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.55, -0.15), 1)).normalized(), rng.uniform(0.06, 0.09), rng.choice(kinds), rng)
            tube(bp, pc, [at - Vector((0, 0, 0.09)), at + Vector((0, 0, 0.035))], 0.008, 0.006, (0.30, 0.48, 0.14), sides=3)
            for t in range(2):
                ang = rng.random() * 6.28
                leaf(bp, pc, at + Vector((math.cos(ang) * 0.004, math.sin(ang) * 0.004, -0.06 - 0.02 * t)),
                     Vector((math.cos(ang), math.sin(ang), 0.4)).normalized(), Vector((0, 0, 1)), rng.uniform(0.06, 0.09), rng)
        if grass:
            for s in range(4):
                x = gx + rng.uniform(-0.35, 0.35)
                if abs(x) < HALF - 0.1:
                    grass_tuft(bp, pc, Vector((x, rng.uniform(-0.8, -0.1), 0.02)), rng.uniform(0.14, 0.24), rng, 0.3)
    pl = to_object(bp, f"SM_Climb2_Ledge_{k}_Plants", pc, mat_leaf, parent=ob)
    return ob, pl


# ---------------------------------------------------------------- summit
SX, SY = 12.0, 16.0
POD = Vector((0.0, 6.0))
POD_R = 2.6


def summit_h(x, y):
    """the plateau's top (Blender: +y back into the mountain, z up)"""
    mound = 0.28 * noise.noise(Vector((x * 0.16, y * 0.16, 1.7))) + 0.10 * noise.noise(Vector((x * 0.45, y * 0.45, 4.2)))
    rise = 0.6 * smooth01((y - 9.0) / 7.0) * (0.6 + 0.4 * noise.noise(Vector((x * 0.2, 2.2, 0.3))))   # gently up at the back
    side = 0.5 * smooth01((abs(x) - 8.0) / 4.0)                                                       # and at the sides
    flat = smooth01(((Vector((x, y)) - POD).length - POD_R) / 1.5)
    path = smooth01((abs(x) - 1.6) / 1.2) if y < POD.y else 1.0                                        # the walk from the lip
    k = flat * path * smooth01((y - 1.0) / 2.0)
    return k * (mound + rise + side)


def summit(mat_grass, mat_leaf):
    bm = bmesh.new()
    cols = {}
    NXs, NYs = 48, 36
    rows = []
    for j in range(NYs + 1):
        t = j / NYs
        y = -0.3 + (SY + 0.3) * (t ** 1.15)                  # rows closer together near the lip
        row = []
        for i in range(NXs + 1):
            x = -SX + 2 * SX * i / NXs
            z = summit_h(x, y)
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    lip = []                                                 # the lip rounding down over the wall's top edge
    for a, (dy, dz) in enumerate(((-0.55, -0.12), (-0.72, -0.40), (-0.70, -0.75), (-0.62, -1.0))):
        lip.append([bm.verts.new((-SX + 2 * SX * i / NXs, dy + 0.06 * nz3(i * 0.7, a, 2.0), dz)) for i in range(NXs + 1)])
    grid = list(reversed(lip)) + rows
    for j in range(len(grid) - 1):
        for i in range(NXs):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for v in bm.verts:
        co, n = v.co, v.normal
        p = 0.5 + 0.5 * nz3(co.x * 0.35, co.y * 0.35, 6.1)
        gc = mix3((0.36, 0.58, 0.14), (0.62, 0.78, 0.24), p)
        gc = mix3(gc, (0.76, 0.74, 0.40), 0.35 * smooth01((nz3(co.x * 0.6, co.y * 0.6, 9.9) - 0.25) / 0.2))   # sunny dry patches
        soil = smooth01((0.55 - n.z) / 0.3)                  # the steep lip: earth and rock
        cols[v] = mix3(gc, (0.42, 0.34, 0.24), soil)
    ob = to_object(bm, "SM_Climb2_Summit", cols, mat_grass)

    rng = random.Random(7)
    clear = lambda x, y: (Vector((x, y)) - POD).length > POD_R + 0.3 and not (abs(x) < 1.5 and y < POD.y)
    bg = bmesh.new()
    gcols = {}
    tufts = 0
    while tufts < 330:
        x, y = rng.uniform(-SX + 0.5, SX - 0.5), rng.uniform(0.3, SY - 0.5)
        if not clear(x, y):
            continue
        grass_tuft(bg, gcols, Vector((x, y, summit_h(x, y) - 0.02)), rng.uniform(0.18, 0.32), rng, rng.random() * 0.5)
        tufts += 1
    gr = to_object(bg, "SM_Climb2_Summit_Grass", gcols, mat_leaf, parent=ob)
    bf = bmesh.new()
    fcols = {}
    nfl = 0
    while nfl < 120:
        cx, cy = rng.uniform(-SX + 1, SX - 1), rng.uniform(0.6, SY - 1)    # flowers in little clusters
        if not clear(cx, cy):
            continue
        kind = rng.choice(("orange", "blue", "pink", "yellow"))
        for s in range(rng.randint(3, 6)):
            x, y = cx + rng.uniform(-0.4, 0.4), cy + rng.uniform(-0.4, 0.4)
            if not clear(x, y):
                continue
            at = Vector((x, y, summit_h(x, y) + rng.uniform(0.12, 0.22)))
            tube(bf, fcols, [at - Vector((0, 0, at.z - summit_h(x, y) + 0.03)), at + Vector((0, 0, 0.035))], 0.008, 0.006, (0.30, 0.48, 0.14), sides=3)
            flower(bf, fcols, at, Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.5, 0.0), 1)).normalized(), rng.uniform(0.06, 0.1), kind, rng)
            nfl += 1
    fl = to_object(bf, "SM_Climb2_Summit_Flowers", fcols, mat_leaf, parent=ob)
    br = bmesh.new()
    rcols = {}
    for (x, y, r) in ((-9.5, 13.0, 1.4), (10.0, 12.0, 1.1), (-10.5, 4.5, 0.8), (8.6, 14.5, 0.9)):
        ret = bmesh.ops.create_icosphere(br, subdivisions=2, radius=r)
        for v in ret["verts"]:
            d = v.co.normalized()
            v.co = v.co * (1.0 + 0.18 * nz3(d.x * 1.6 + x, d.y * 1.6, d.z * 1.6)) * Vector((1.0, 0.9, 0.7))
            v.co += Vector((x, y, summit_h(x, y) + r * 0.25))
    bmesh.ops.recalc_face_normals(br, faces=br.faces)
    br.normal_update()
    for v in br.verts:
        moss = smooth01((v.normal.z - 0.1) / 0.4)
        rcols[v] = mix3(mix3((0.36, 0.36, 0.36), (0.60, 0.59, 0.56), v.normal.z * 0.5 + 0.5), (0.36, 0.60, 0.14), moss)
    rk = to_object(br, "SM_Climb2_Summit_Rocks", rcols, bpy.data.materials["M_Climb2_Ledge"], parent=ob)
    spot = bpy.data.objects.new("Podium_Spot", None)
    spot.empty_display_type = 'ARROWS'
    spot.location = (POD.x, POD.y, 0.0)
    bpy.context.scene.collection.objects.link(spot)
    spot.parent = ob
    return ob, [gr, fl, rk, spot]


def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                              export_materials='EXPORT', export_extras=True, export_image_format='AUTO',
                              export_cameras=False, export_lights=False, export_vertex_color='MATERIAL', export_normals=True)


def tris(o):
    if o.type != 'MESH':
        return 0
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rock = vc_mat("M_Climb2_Ledge", 0.84, tex=detail_pair("J2", "Climb2Ledge"))
    grassm = vc_mat("M_Climb2_Grass", 0.9, tex=detail_pair("G", "Climb2Grass"))
    leafm = vc_mat("M_Climb2_Leaf", 0.6, double=True)
    report = {}
    led = []
    for k in range(1, 6):
        ob, pl = ledge(k, rock, leafm)
        ob.location = (0, 0, (k - 1) * 1.2)                  # display layout only: exported at the origin below
        led += [ob, pl]
        report[ob.name] = {"rock": tris(ob), "plants": tris(pl)}
    sm, kids = summit(grassm, leafm)
    report[sm.name] = {"plateau": tris(sm), **{c.name: tris(c) for c in kids if c.type == 'MESH'}}
    for o in led:
        if o.parent is None:
            o.location = (0, 0, 0)
    out = OUT.rstrip("/\\")
    export(led, out + "/climb2-ledge.glb")
    export([sm] + kids, out + "/climb2-summit.glb")
    for i, o in enumerate([o for o in led if o.parent is None]):   # the .blend: ledges side by side, summit behind
        o.location = (0, 0, i * 1.2)
    sm.location = (0, 3, 0)
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    report["bytes"] = {f: os.path.getsize(out + "/" + f) for f in ("climb2-ledge.glb", "climb2-summit.glb")}
    print("CLIMB2_PROPS", report)


main()
