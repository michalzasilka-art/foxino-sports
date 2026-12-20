"""Jungle Climb ledges and summit (B3, climb2). Vertex-coloured, smooth, metres, Z up (GLB +Y up).

  blender -b --factory-startup -P climb2_props.py -- <models_out_dir> [<blend_out>] [<tex_work_dir>]

climb2-ledge.glb   SM_Climb2_Ledge_1 .. _5: one mossy ledge per zone (ledge k tops zone k; 5 = the summit lip), the same
                   contract as SM_Climb_Ledge: 8 m wide (x -4..4), about 1 m deep, 0.4 m thick, top at the origin, the
                   back 0.2 m into the wall (GLB -Z), the front toward the climber (GLB +Z); the ends are flat so ledges
                   chain end to end. Each has a child SM_Climb2_Ledge_<k>_Plants (vines hanging from the lip, flowers on
                   it; double-sided M_Climb2_Leaf). Vines and flowers keep clear of the four lanes (x = -2.7, -0.9,
                   0.9, 2.7 +- 0.45): they sit at x ~ -3.6, -1.8, 0, 1.8, 3.6.
                   Rock material M_Climb2_Ledge: one 2048 toon atlas for the five ledges (flat tone steps, ink cracks,
                   moss caps with drips; extras toon 1, grainMean 1: draw unlit), vertex colour white.
climb2-summit.glb  SM_Climb2_Summit (grassy plateau, 24 m wide x -12..12, 16 m deep: GLB z 0 .. -16, top near y=0, its
                   front lip rounds down to y=-1.0 at z=+0.6..+0.7 to tuck over the wall's top edge; M_Climb2_Grass with the
                   G detail pair), children SM_Climb2_Summit_Grass (tufts), SM_Climb2_Summit_Flowers, SM_Climb2_Summit_Rocks
                   (mossy boulders at the back corners), SM_Climb2_Summit_Plants (ferns, big leaves), and
                   SM_Climb2_Summit_Podium: three mossy stone steps (ref9, no numbers) on a flat clear disc 6 m back
                   from the lip (the empty Podium_Spot, on the ground at its middle). Empties Podium_1 / _2 / _3 stand
                   on top of the 1st (1.0 m), 2nd (0.7 m) and 3rd (0.45 m) step, Podium_4 on the grass toward the
                   drop; the layout is climb.js's buildPodium once the GLB is turned pi like the ledges.
                   Toon atlases (1024): M_Climb2_Grass (the plateau), M_Climb2_Podium (the steps and the boulders).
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
import climb2_toonbake as TB  # noqa: E402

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


def box_uv(co, n, rep=2.0):
    a = (abs(n.x), abs(n.y), abs(n.z))
    if a[0] >= a[1] and a[0] >= a[2]:
        return (co.y / rep, co.z / rep)
    if a[1] >= a[2]:
        return (co.x / rep, co.z / rep)
    return (co.x / rep, co.y / rep)


def to_object(bm, name, cols, mat, uvfn=None, parent=None, smooth=True, rep=2.0):
    """bmesh -> object; cols: {vert: (r, g, b) sRGB}; uvs box-projected by each face's main axis (2 m repeat)"""
    bm.normal_update()
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uvl].uv = box_uv(lp.vert.co, f.normal, rep)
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


# ---------------------------------------------------------------- more plants (ref10 / ref11)
def ribbon_tri(bm, cols, a, b, c, ca, cb, cc):
    vs = [bm.verts.new(p) for p in (a, b, c)]
    for v, col in zip(vs, (ca, cb, cc)):
        cols[v] = col
    bm.faces.new(vs)
    return vs


def fern(bm, cols, at, size, rng, n=7, droop=1.5):
    """a fern: n fronds arching up and out from one root, each a comb of leaflet triangles on a shared spine"""
    up = Vector((0, 0, 1))
    root = bm.verts.new(at - Vector((0, 0, 0.03)))          # (the root sits in the ground: attached)
    cols[root] = (0.20, 0.34, 0.10)
    a0 = rng.random() * 6.28
    dk, lt = mix3((0.20, 0.42, 0.10), (0.30, 0.52, 0.12), rng.random()), mix3((0.48, 0.72, 0.18), (0.62, 0.82, 0.26), rng.random())
    for f in range(n):
        ang = a0 + f * 2 * math.pi / n + rng.uniform(-0.25, 0.25)
        out = Vector((math.cos(ang), math.sin(ang), 0))
        side = Vector((-math.sin(ang), math.cos(ang), 0))
        L = size * rng.uniform(0.75, 1.1)
        el = rng.uniform(0.95, 1.25)
        segs = 7
        p = at.copy()
        prev = root
        for i in range(segs):
            t0, t1 = i / segs, (i + 1) / segs
            a = el - droop * t1
            d = out * math.cos(a) + up * math.sin(a)
            q = p + d * (L / segs)
            v = bm.verts.new(q)
            cols[v] = mix3(dk, lt, t1 * 0.6)
            w = L * 0.20 * math.sin(math.pi * (0.15 + 0.85 * t0)) + 0.01
            for sg in (1, -1):
                tip = p + side * (sg * w) + d * (w * 0.55) - up * (w * 0.12)
                tv = bm.verts.new(tip)
                cols[tv] = lt
                bm.faces.new((prev, v, tv) if sg > 0 else (v, prev, tv))
            prev, p = v, q


def blade(bm, cols, base_v, base, d, side, length, width, c0, c1, fold=0.25):
    """a long pointed leaf from a shared base vertex: mid ridge + two edges + tip (4 triangles)"""
    nrm = side.cross(d).normalized()
    mid = base + d * (length * 0.5)
    l = mid + side * width - nrm * (width * fold)
    r = mid - side * width - nrm * (width * fold)
    m = bm.verts.new(mid + nrm * (width * 0.15))
    lv, rv = bm.verts.new(l), bm.verts.new(r)
    tip = bm.verts.new(base + d * length)
    cols[m], cols[lv], cols[rv], cols[tip] = mix3(c0, c1, 0.5), mix3(c0, c1, 0.6), mix3(c0, c1, 0.6), c1
    for f in ((base_v, m, lv), (base_v, rv, m), (m, tip, lv), (m, rv, tip)):
        bm.faces.new(f)


def bromeliad(bm, cols, at, size, rng):
    """a jungle rosette: green outer straps, red-orange inner ones (ref7 / ref11)"""
    up = Vector((0, 0, 1))
    base = bm.verts.new(at - Vector((0, 0, 0.03)))
    cols[base] = (0.28, 0.40, 0.12)
    a0 = rng.random() * 6.28
    for ring, (n, el, ln, c0, c1) in enumerate(((8, 0.55, 1.0, (0.22, 0.46, 0.10), (0.50, 0.74, 0.20)),
                                               (6, 1.05, 0.75, (0.90, 0.30, 0.06), (1.00, 0.62, 0.12)))):
        for k in range(n):
            ang = a0 + ring * 0.4 + k * 2 * math.pi / n + rng.uniform(-0.15, 0.15)
            out = Vector((math.cos(ang), math.sin(ang), 0))
            e = el + rng.uniform(-0.12, 0.12)
            d = (out * math.cos(e) + up * math.sin(e)).normalized()
            side = Vector((-math.sin(ang), math.cos(ang), 0))
            blade(bm, cols, base, at, d, side, size * ln * rng.uniform(0.85, 1.1), size * 0.09, c0, c1)


def big_leaf(bm, cols, at, d, size, rng):
    """a broad heart-shaped jungle leaf on a short stalk (no holes): a fan of triangles round its middle"""
    up = Vector((0, 0, 1))
    side = d.cross(up).normalized() if abs(d.z) < 0.99 else Vector((1, 0, 0))
    nrm = side.cross(d).normalized()
    stalk_top = at + d * (size * 0.30)
    tube(bm, cols, [at - Vector((0, 0, 0.04)), at + d * (size * 0.15), stalk_top], 0.012, 0.009, (0.24, 0.42, 0.12), sides=3,
         rot=rng.random() * 2.1)                          # (turned at random: two stalks never share a plane)
    dk, lt = (0.12, 0.36, 0.10), mix3((0.30, 0.60, 0.14), (0.42, 0.70, 0.18), rng.random())
    cen = stalk_top + d * (size * 0.5)
    c = bm.verts.new(cen + nrm * (size * 0.04))
    cols[c] = lt
    st = bm.verts.new(stalk_top)                              # the notch at the stalk
    cols[st] = dk
    ring = [st]
    for k in range(1, 12):                                    # heart outline round from one lobe to the tip to the other
        ang = -math.pi + 2 * math.pi * k / 12
        r = size * 0.5 * (1.0 + 0.18 * math.cos(ang))        # wide lobes, a pointed tip
        px, py = math.cos(ang) * r, math.sin(ang) * r * 0.8
        if k in (1, 11):
            px += size * 0.12
        sag = -0.12 * size * (py / size) ** 2 * 4
        v = bm.verts.new(cen + d * px + side * py + nrm * sag)
        cols[v] = mix3(lt, dk, 0.35 + 0.3 * rng.random())
        ring.append(v)
    ring.append(st)
    for a, b in zip(ring, ring[1:]):
        bm.faces.new((c, a, b))


def fringe(bm, cols, p0, p1, p2, w, c0, c1):
    """moss hanging over a lip: a ribbon from inside the rock (p0) over the nose (p1) down to a point (p2)"""
    s = Vector((w, 0, 0))
    a, b = bm.verts.new(p0 - s), bm.verts.new(p0 + s)
    c, d = bm.verts.new(p1 - s * 0.8), bm.verts.new(p1 + s * 0.8)
    t = bm.verts.new(p2)
    for v in (a, b, c, d):
        cols[v] = c0
    cols[t] = c1
    bm.faces.new((a, b, d))
    bm.faces.new((a, d, c))
    bm.faces.new((c, d, t))


def root_over(bm, cols, pts, r0, r1, col):
    tube(bm, cols, pts, r0, r1, col, sides=5, rot=0.3)


# ---------------------------------------------------------------- ledges (ref11: one look per zone)
LEDGE_PROFILE = [(0.20, 0.06), (-0.20, 0.0), (-0.50, -0.005), (-0.72, -0.018), (-0.86, -0.04), (-0.95, -0.08),
                 (-0.99, -0.13), (-0.99, -0.19), (-0.95, -0.25), (-0.87, -0.31), (-0.74, -0.36), (-0.52, -0.39),
                 (-0.20, -0.40), (0.20, -0.40)]
BLOCK_PROFILE = [(0.20, 0.06), (-0.20, 0.0), (-0.47, -0.002), (-0.50, -0.003), (-0.53, -0.003), (-0.60, -0.004), (-0.86, -0.012), (-0.95, -0.03), (-0.99, -0.07),
                 (-0.99, -0.180), (-0.965, -0.205), (-0.99, -0.230), (-0.99, -0.33), (-0.96, -0.38), (-0.88, -0.41),
                 (-0.20, -0.42), (0.20, -0.42)]             # zone 3: a cut-stone slab, two courses (joint at -0.205)
ZONE = {   # rock dark/light, moss amount, top kind, flower kinds
    1: ((0.40, 0.31, 0.22), (0.70, 0.58, 0.44), 0.35, "earth", ("orange",)),
    2: ((0.42, 0.41, 0.38), (0.70, 0.68, 0.62), 1.00, "moss", ("blue", "white")),
    3: ((0.50, 0.47, 0.37), (0.76, 0.71, 0.56), 0.55, "stone", ("orange",)),
    4: ((0.19, 0.22, 0.22), (0.42, 0.45, 0.44), 0.45, "moss", ("orange",)),
    5: ((0.50, 0.40, 0.30), (0.78, 0.66, 0.52), 0.50, "grass", ("white", "yellow")),
}
FLOWER["white"] = ((0.95, 0.95, 0.90), (1.0, 1.0, 0.97))
NX = 56
HALF = 4.0


def ledge_shape(k, x):
    env = end_env(x, HALF, 0.4)
    s = k * 3.1
    if k == 3:                                               # cut stone: straighter
        return 0.03 * env * nz3(x * 0.4 + s, 3.3, 1.1), 0.01 * env * nz3(x * 1.1 + s, 7.7, 2.2), 1.0
    lip = 0.13 * env * nz3(x * 0.55 + s, 3.3, 1.1) + 0.04 * env * nz3(x * 1.7 + s, 1.3, 4.1)
    sag = 0.03 * env * nz3(x * 1.1 + s, 7.7, 2.2)
    thick = 1.0 + 0.3 * env * nz3(x * 0.7 + s, 5.5, 8.8)
    return lip, sag, thick


def block_joints(k):
    """zone 3: the vertical joints of the two courses, staggered (x positions)"""
    rng = random.Random(300 + k)
    out = []
    for c in range(2):
        x, js = -HALF + rng.uniform(0.3, 0.9) + 0.45 * c, []
        while x < HALF - 0.3:
            js.append(x)
            x += rng.uniform(0.85, 1.25)
        out.append(js)
    return out


def ledge_ring(k, x, prof):
    lip, sag, thick = ledge_shape(k, x)
    pts = []
    for (y, z) in prof:
        front = smooth01((-y - 0.3) / 0.5)
        yy = y + lip * front
        zz = z + sag * front * (1.0 if z > -0.05 else 0.4)
        if z < -0.05:
            zz = -0.05 + (zz + 0.05) * thick
        if z > -0.05 and -0.92 < y < 0.15:              # a moss / grass cushion on the top, rounding over the lip
            zz += (0.05 if ZONE[k][3] == "moss" else 0.035) * smooth01((0.15 - y) / 0.3) * (0.6 + 0.4 * nz3(x * 2.1 + k, y * 2, 3.3))
        pts.append(Vector((x, yy, zz)))
    return pts


def top_z(ring, y):
    """the top surface z of a ring at depth y"""
    best = None
    for p, q in zip(ring, ring[1:]):
        if min(p.y, q.y) - 1e-6 <= y <= max(p.y, q.y) + 1e-6 and min(p.z, q.z) > -0.12:
            t = 0.0 if abs(q.y - p.y) < 1e-9 else (y - p.y) / (q.y - p.y)
            z = p.z + (q.z - p.z) * t
            best = z if best is None else max(best, z)
    return best if best is not None else 0.0


def front_y(ring, z):
    """the front-most surface y of a ring at height z"""
    best = None
    for p, q in zip(ring, ring[1:]):
        if min(p.z, q.z) - 1e-6 <= z <= max(p.z, q.z) + 1e-6 and min(p.y, q.y) < -0.4:
            t = 0.0 if abs(q.z - p.z) < 1e-9 else (z - p.z) / (q.z - p.z)
            y = p.y + (q.y - p.y) * t
            best = y if best is None else min(best, y)
    return best if best is not None else -0.9


def ledge(k, mat_rock, mat_leaf):
    dk, lt, mossamt, top, kinds = ZONE[k]
    prof = BLOCK_PROFILE if k == 3 else LEDGE_PROFILE
    joints = block_joints(k) if k == 3 else [[], []]
    xs = [-HALF + 2 * HALF * i / NX for i in range(NX + 1)]
    for js in joints:                                       # sharp joints: stations either side of each
        for j in js:
            xs += [j - 0.03, j + 0.03]
    xs = sorted(set(round(x, 4) for x in xs))
    bm = bmesh.new()
    cols = {}
    stations, rings = [], {}
    for x in xs:
        pts = ledge_ring(k, x, prof)
        rings[x] = pts
        stations.append([bm.verts.new(p) for p in pts])
    m = len(prof)
    for i in range(len(xs) - 1):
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

    def joint_at(co):                                       # zone 3: 1 on a joint of the front face or the top
        if k != 3:
            return 0.0
        if co.y > -0.9:                                     # the top: flagstones (the upper course's joints, one row joint)
            if co.z < -0.03 or co.y > 0.0:
                return 0.0
            return 1.0 if any(abs(co.x - j) < 0.035 for j in joints[0]) or abs(co.y + 0.5) < 0.03 else 0.0
        if abs(co.z + 0.205 * 1.0) < 0.02:
            return 1.0
        c = 0 if co.z > -0.205 else 1
        return 1.0 if any(abs(co.x - j) < 0.035 for j in joints[c]) and -0.40 < co.z < -0.01 else 0.0
    if k == 3:                                              # push the joints in: real grooves
        for v in bm.verts:
            if joint_at(v.co) > 0.5 and v.co.y < -0.94:
                v.co.y += 0.028
            elif joint_at(v.co) > 0.5:
                v.co.z -= 0.015
        bm.normal_update()
    for v in bm.verts:
        co, n = v.co, v.normal
        rock = mix3(dk, lt, (0.35 + 0.65 * smooth01(n.z * 0.5 + 0.5)) * (0.7 + 0.3 * nz3(co.x * 1.3 + k, co.z * 3, 1.0)))
        if k == 3:                                          # per-block tone
            c = 0 if co.z > -0.205 else 1
            bi = sum(1 for j in joints[c] if j < co.x)
            rock = mix3(rock, mix3(dk, lt, 0.5), 0.25 * ((bi * 0.618 + c * 0.3) % 1.0))
            rock = mix3(rock, (0.24, 0.25, 0.16), 0.7 * joint_at(co))
        under = smooth01((-n.z - 0.5) / 0.4)
        rock = mix3(rock, mix3(dk, (0.18, 0.20, 0.15), 0.5), 0.5 * under)
        patch = 0.5 + 0.5 * nz3(co.x * 0.9 + k * 2.3, co.y * 0.9, 2.2)
        topf = smooth01((n.z - 0.35) / 0.35)
        drip = smooth01((n.z + 0.45) / 0.3) * smooth01((patch - (1.0 - mossamt)) / 0.15) * smooth01((co.z + 0.26 + 0.08 * patch) / 0.1)
        moss = mix3((0.36, 0.56, 0.10), (0.64, 0.80, 0.18), patch)
        if top == "earth":                                  # ref11 #1: brown earth on top, green at its edges
            edge = smooth01((abs(co.x) - 3.0) / 0.6) + smooth01((-co.y - 0.90) / 0.06)      # the ends and the front rim
            earth = mix3((0.42, 0.27, 0.14), (0.58, 0.40, 0.22), patch)
            col = mix3(rock, mix3(earth, moss, min(1.0, edge * 0.8)), topf)
            col = mix3(col, moss, 0.6 * drip * smooth01((patch - 0.55) / 0.1))
        elif top == "stone":                                # ref11 #3: flat stones on top, moss in patches and joints
            col = mix3(rock, moss, min(1.0, topf * smooth01((patch - 0.45) / 0.15) + 0.8 * joint_at(co) + 0.6 * drip * smooth01((patch - 0.5) / 0.1)))
        elif top == "grass":
            gc = mix3((0.44, 0.64, 0.16), (0.68, 0.80, 0.26), patch)
            col = mix3(rock, gc, min(1.0, topf + drip) * 0.95)
        else:                                               # moss blanket (zone 2 all of it, zone 4 in patches)
            amt = topf * (1.0 if mossamt >= 1.0 else smooth01((patch - (1.0 - mossamt)) / 0.2)) + drip
            col = mix3(rock, moss if k != 4 else mix3((0.22, 0.42, 0.12), (0.46, 0.66, 0.16), patch), min(1.0, amt) * 0.95)
        cols[v] = col
    ob = to_object(bm, f"SM_Climb2_Ledge_{k}", cols, mat_rock)
    ob.location = (0, 0, 0)

    def ring_at(x):
        return rings[min(rings, key=lambda q: abs(q - x))]

    # plants. Lanes (x = -2.7, -0.9, 0.9, 2.7 +- 0.45) stay clear below the ledge: only the gaps get hanging things
    rng = random.Random(100 + k)
    bp = bmesh.new()
    pc = {}
    for gx in GAPS:
        vx = []
        nv = {1: 1, 2: 1, 3: 3, 4: 3, 5: 1}[k]
        for s in range(nv + rng.choice((0, 1))):
            x = gx + rng.uniform(-0.26, 0.26)
            if abs(x) > HALF - 0.15 or any(abs(x - q) < 0.12 for q in vx):
                continue
            vx.append(x)
            lip, sag, thick = ledge_shape(k, x)
            nose = Vector((x, -0.99 + lip + rng.uniform(0.03, 0.06), -0.17))
            vine(bp, pc, nose, rng.uniform(0.45, 1.3) * (1.25 if k in (3, 4) else 1.0), Vector((0, -1, 0)), rng)
        placed = []
        nfl = {1: 2, 2: 3, 3: 1, 4: 0, 5: 5}[k]
        for s in range(nfl):                                # flowers on the lip top
            x = gx + rng.uniform(-0.36, 0.36)
            if any(abs(x - q) < 0.17 for q in placed) or abs(x) > HALF - 0.2:
                continue
            placed.append(x)
            lip, sag, thick = ledge_shape(k, x)
            y = rng.uniform(-0.80, -0.45) + lip * 0.8
            at = Vector((x, y, 0.05 + sag * 0.5 + rng.uniform(0.0, 0.03)))
            flower(bp, pc, at, Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.55, -0.15), 1)).normalized(), rng.uniform(0.06, 0.09), rng.choice(kinds), rng)
            tube(bp, pc, [at - Vector((0, 0, 0.09)), at + Vector((0, 0, 0.035))], 0.008, 0.006, (0.30, 0.48, 0.14), sides=3)
            ang0 = rng.random() * 6.28
            for t in range(2):
                ang = ang0 + t * rng.uniform(2.0, 4.2)         # (the two leaves well apart: never one plane)
                leaf(bp, pc, at + Vector((math.cos(ang) * 0.004, math.sin(ang) * 0.004, -0.06 - 0.02 * t)),
                     Vector((math.cos(ang), math.sin(ang), 0.4)).normalized(), Vector((0, 0, 1)), rng.uniform(0.06, 0.09), rng)
        if top == "grass":
            for s in range(9):
                x = gx + rng.uniform(-0.42, 0.42)
                if abs(x) < HALF - 0.1:
                    grass_tuft(bp, pc, Vector((x, rng.uniform(-0.85, -0.1), 0.03)), rng.uniform(0.14, 0.26), rng, 0.25)
    # big plants at the two ends only (gaps -3.6 / 3.6: more than 0.45 m from the outer lanes)
    for sx in (-1, 1):
        x = sx * (3.62 + rng.uniform(-0.05, 0.05))
        at = Vector((x, -0.55 + rng.uniform(-0.05, 0.05), 0.04))
        if k == 1:
            fern(bp, pc, at, 0.45, rng)
        elif k == 2:
            fern(bp, pc, at + Vector((0, 0.25, 0.02)), 0.40, rng, n=6)
        elif k == 4:
            bromeliad(bp, pc, at, 0.42, rng)
            big_leaf(bp, pc, at + Vector((-sx * 0.05, 0.30, 0.0)), Vector((sx * 0.25, -0.5, 0.75)).normalized(), 0.55, rng)
            big_leaf(bp, pc, at + Vector((sx * 0.12, 0.22, 0.0)), Vector((-sx * 0.15, -0.4, 0.85)).normalized(), 0.45, rng)
        elif k == 5:
            fern(bp, pc, at + Vector((0, 0.2, 0)), 0.32, rng, n=5)
    # zone 1: roots over the front (ref11 #1); zone 3: a thick root round the left end (ref11 #3)
    root_c = (0.40, 0.27, 0.16)
    if k == 1:
        for (xa, dx, r, ph) in ((-3.25, 0.45, 0.055, 0.0), (-2.0, -0.35, 0.045, 1.3), (-0.55, 0.30, 0.05, 2.1),
                                (0.75, -0.40, 0.042, 3.3), (2.05, 0.35, 0.055, 4.2), (3.05, -0.30, 0.04, 5.0)):
            pts = []
            for i in range(15):
                t = i / 14
                x = xa + dx * t + 0.07 * math.sin(t * 7.0 + ph)
                rg = ring_at(x)
                ye = front_y(rg, -0.06)
                zmin = min(q.z for q in rg) + 0.07
                if t < 0.35:                                # over the top toward the nose
                    y = -0.30 + (ye + 0.04 + 0.30) * (t / 0.35)
                    z = top_z(rg, y) + r * 0.35
                    pts.append(Vector((x, y, z)))
                else:                                       # down the front and under, half sunk in the rock
                    z = -0.07 + (zmin + 0.07) * ((t - 0.35) / 0.65)
                    pts.append(Vector((x, front_y(rg, z) + r * 0.5, z)))
            root_over(bp, pc, pts, r, r * 0.45, mix3(root_c, (0.52, 0.38, 0.24), rng.random()))
    if k == 3:
        pts = []
        for i in range(12):
            t = i / 11
            x = -3.85 + 0.25 * math.sin(t * 3.0)
            rg = ring_at(x)
            z = 0.12 - 0.95 * t
            if z > -0.02:
                y = -0.2 - 0.8 * (t / 0.15)
                y = max(y, front_y(rg, -0.04) - 0.03)
            elif z > -0.40:
                y = front_y(rg, z) - 0.045
            else:
                y = -0.98 + 0.1 * (z + 0.40)
            pts.append(Vector((x, y, min(z, 0.08))))
        root_over(bp, pc, pts, 0.09, 0.04, root_c)
    # zone 2: moss hanging over the whole lip in fringes (ref5 / ref11 #2); it stays on the ledge's own front
    if k == 2:
        x, n = -HALF + 0.07, 0
        while x < HALF - 0.07:
            rg = ring_at(x)
            gap = min(abs(x - g) for g in GAPS) < 0.4
            L = rng.uniform(0.08, 0.30) * (1.0 if n % 2 else 0.6) + (rng.uniform(0.1, 0.3) if gap else 0.0)
            off = 0.014 * (n % 4)                            # (strips that overlap never share a plane: 4 depths)
            w = rng.uniform(0.028, 0.042)
            rows = []
            for (z, ww, out) in ((-0.03, 1.0, None), (-0.08, 0.95, 0.03), (-0.10 - 0.55 * L, 0.85, 0.04), (-0.10 - L, 0.4, 0.05)):
                lying = out is None or out < 0.035             # the part lying over the lip: apart in z; the hanging part: in y
                if out is None:
                    y = front_y(rg, -0.10) + 0.16
                else:
                    y = front_y(rg, max(z, min(q.z for q in rg) + 0.05)) - out - (0.0 if lying else off)
                xx = x + (0.0 if out is None else rng.uniform(-0.012, 0.012))
                zz = z - (off if lying else 0.0)
                tl = 0.12 * ((n % 5) - 2) * w * ww                  # each strip turned a little its own way (5 turns)
                dy, dz = (0.0, tl) if lying else (tl, 0.0)
                rows.append((bp.verts.new((xx - w * ww, y - dy, zz - dz)), bp.verts.new((xx + w * ww, y + dy, zz + dz))))
            for j, (a, b) in enumerate(rows):
                pc[a] = pc[b] = mix3((0.36, 0.56, 0.10), (0.62, 0.80, 0.20), j / 3.0 + rng.uniform(-0.15, 0.15))
            for (a, b), (c, d) in zip(rows, rows[1:]):
                bp.faces.new((a, b, d))
                bp.faces.new((a, d, c))
            x += rng.uniform(0.042, 0.058)
            n += 1
    pl = to_object(bp, f"SM_Climb2_Ledge_{k}_Plants", pc, mat_leaf, parent=ob)
    return ob, pl


# ---------------------------------------------------------------- summit
SX, SY = 12.0, 16.0
POD = Vector((0.0, 6.0))
POD_R = 2.6
# the podium as climb.js lays it out (its group is not turned; the summit GLB is placed turned pi like the ledges, so
# here x is mirrored): 1st in the middle 1.0 m, 2nd 0.7 m and 3rd 0.45 m; blocks 1.08 wide, 1.1 deep. Front (the
# podium camera's side) = Blender +Y (the GLB's -Z, turned to the game's +Z).
PODIUM = ((1, 0.0, 1.00), (2, 1.12, 0.70), (3, -1.12, 0.45))


def summit_h(x, y):
    """the plateau's top (Blender: +y back into the mountain, z up)"""
    mound = 0.45 * noise.noise(Vector((x * 0.14, y * 0.14, 1.7))) + 0.14 * noise.noise(Vector((x * 0.4, y * 0.4, 4.2)))
    rise = 0.6 * smooth01((y - 9.0) / 7.0) * (0.6 + 0.4 * noise.noise(Vector((x * 0.2, 2.2, 0.3))))   # gently up at the back
    side = 0.5 * smooth01((abs(x) - 8.0) / 4.0)                                                       # and at the sides
    flat = smooth01(((Vector((x, y)) - POD).length - POD_R) / 1.5)
    path = smooth01((abs(x) - 1.6) / 1.2) if y < POD.y else 1.0                                        # the walk from the lip
    k = flat * path * smooth01((y - 1.0) / 2.0)
    return k * (mound + rise + side)


def _rounded(p, k=4):
    nrm = (abs(p.x) ** k + abs(p.y) ** k + abs(p.z) ** k) ** (1.0 / k)
    inf = max(abs(p.x), abs(p.y), abs(p.z))
    return p * (inf / nrm) if nrm > 0 else p


def podium(mat_rock, mat_leaf):
    """three chunky warm stone blocks, rounded, each with a thick moss cap draping over its top edges (ref9), no numbers.
    The cap's top is the step height (1.0 / 0.7 / 0.45), where the Podium_N empties stand."""
    bm = bmesh.new()
    cols = {}
    spans = []                                                # (first, end, part) vertex ranges: new vertices go at the end
    for (place, x, h) in PODIUM:
        for part in ("stone", "cap"):
            n0 = len(bm.verts)
            ret = bmesh.ops.create_cube(bm, size=2.0)
            bmesh.ops.subdivide_edges(bm, edges=list({e for v in ret["verts"] for e in v.link_edges}),
                                      cuts=6 if part == "stone" else 5, use_grid_fill=True)
            bm.verts.ensure_lookup_table()
            for v in list(bm.verts)[n0:]:
                q = _rounded(v.co.copy(), 4 if part == "stone" else 5)
                if part == "stone":
                    sx, sy, z0, z1 = 0.54, 0.55, -0.25, h - 0.05
                    w = Vector((q.x * sx, q.y * sy, z0 + (z1 - z0) * (q.z + 1) / 2))
                    bump = 0.012 * nz3(w.x * 2.3 + place * 5, w.y * 2.3, w.z * 2.3)     # (toon: clean block faces)
                    dirv = Vector((q.x, q.y, 0)).normalized() if abs(q.z) < 0.95 else Vector((0, 0, 1))
                    v.co = Vector((x + w.x, POD.y + w.y, w.z)) + dirv * (bump if abs(q.z) < 0.95 else 0.0)
                else:
                    ang = math.atan2(q.y, q.x)
                    drape = 0.04 + 0.07 * max(0.0, nz3(math.cos(ang) * 3.1 + place * 3, math.sin(ang) * 3.1, 5.5)) ** 1.2   # (the drips are painted below)
                    zb, zt = h - 0.05 - drape, h + 0.006 * nz3(q.x * 4 + place, q.y * 4, 1.0)
                    lump = 0.012 * nz3(q.x * 5 + place, q.y * 5, q.z * 5)            # moss cushions, not a mattress
                    side = Vector((q.x, q.y, 0)).normalized() if abs(q.z) < 0.95 else Vector()
                    v.co = Vector((x + q.x * 0.556, POD.y + q.y * 0.566, zb + (zt - zb) * (q.z + 1) / 2)) + side * lump
            spans.append((n0, len(bm.verts), part))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    for i, v in enumerate(bm.verts):
        co, n = v.co, v.normal
        place = min(PODIUM, key=lambda t: abs(t[1] - co.x))
        h = place[2]
        p = 0.5 + 0.5 * nz3(co.x * 2.2, co.y * 2.2, co.z * 2.2 + 3.0)
        if next(pt for (a, b, pt) in spans if a <= i < b) == "stone":
            band = 0.5 + 0.5 * math.sin(co.z * 19.0 + 3.0 * nz3(co.x * 1.5, co.y * 1.5, 2.0))   # faint layers in the stone
            rock = mix3((0.58, 0.42, 0.26), (0.90, 0.72, 0.48), 0.35 + 0.35 * p + 0.3 * (0.5 + 0.5 * n.z))   # warm tan (ref9)
            rock = mix3(rock, (0.50, 0.40, 0.29), 0.25 * band)
            crk = smooth01((0.05 - abs(nz3(co.x * 3.0 + 7, co.y * 3.0, co.z * 3.0))) / 0.04)   # a few dark cracks
            rock = mix3(rock, (0.30, 0.24, 0.17), 0.7 * crk)
            rock = mix3(rock, (0.30, 0.25, 0.19), 0.6 * smooth01((0.08 - co.z) / 0.25))      # earthy at the foot
            streak = smooth01((p - 0.66) / 0.06) * smooth01((co.z - (h - 0.6)) / 0.15)      # moss running down a little
            cols[v] = mix3(rock, (0.34, 0.54, 0.10), 0.8 * streak)
        else:
            low = smooth01((h - 0.03 - co.z) / 0.15)
            cols[v] = mix3(mix3((0.44, 0.64, 0.13), (0.68, 0.82, 0.22), p), (0.24, 0.42, 0.08), 0.75 * low)
    ob = to_object(bm, "SM_Climb2_Summit_Podium", cols, mat_rock, rep=0.9)
    # at the base: small ferns at the corners and little flower clusters (kept low in front of the steps)
    rng = random.Random(55)
    bp = bmesh.new()
    pc = {}
    for (cx, cy) in ((-1.78, POD.y - 0.5), (1.78, POD.y - 0.45), (-1.75, POD.y + 0.55), (1.76, POD.y + 0.6), (-0.3, POD.y - 0.72), (0.6, POD.y - 0.74)):
        fern(bp, pc, Vector((cx, cy, 0.0)), rng.uniform(0.26, 0.36), rng, n=6)
    for (cx, cy, kind_) in ((-1.25, POD.y + 0.72, "white"), (0.15, POD.y + 0.74, "yellow"), (1.3, POD.y + 0.73, "white"), (-1.85, POD.y + 0.05, "orange"), (1.86, POD.y - 0.05, "blue")):
        for k in range(rng.randint(4, 6)):
            x, y = cx + rng.uniform(-0.22, 0.22), cy + rng.uniform(-0.06, 0.1)
            at = Vector((x, y, rng.uniform(0.08, 0.16)))
            fn, fs = Vector((rng.uniform(-0.3, 0.3), rng.uniform(0.0, 0.5), 1)).normalized(), rng.uniform(0.05, 0.075)
            tube(bp, pc, [Vector((x, y, -0.03)), at + fn * (fs * 0.25)], 0.007, 0.001, (0.30, 0.48, 0.14), sides=3, rot=rng.random() * 2)
            flower(bp, pc, at, fn, fs, kind_, rng)
    pl = to_object(bp, "SM_Climb2_Summit_Podium_Plants", pc, mat_leaf, parent=ob)
    return ob, pl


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
        p1 = smooth01(0.5 + 0.9 * nz3(co.x * 0.16, co.y * 0.16, 6.1))           # big patches: deep green .. mid green
        p2 = smooth01(0.5 + 1.2 * nz3(co.x * 0.42, co.y * 0.42, 2.7))           # smaller: yellow-green tufts of light
        gc = mix3((0.17, 0.38, 0.07), (0.38, 0.60, 0.13), p1)
        gc = mix3(gc, (0.64, 0.78, 0.20), 0.75 * smooth01((p2 - 0.55) / 0.3))
        gc = mix3(gc, (0.76, 0.74, 0.34), 0.35 * smooth01((nz3(co.x * 0.6, co.y * 0.6, 9.9) - 0.3) / 0.15))   # sunny dry spots
        steep = smooth01((0.6 - n.z) / 0.3)                  # the lip (ref9): warm rock with moss rolling over its top
        rk = mix3((0.50, 0.40, 0.30), (0.74, 0.62, 0.48), 0.5 + 0.5 * nz3(co.x * 1.3, co.z * 2, 4.4))
        mossy = smooth01((co.z + 0.35 + 0.2 * nz3(co.x * 0.8, 1.0, 7.0)) / 0.12)
        cols[v] = mix3(gc, mix3(rk, (0.42, 0.62, 0.14), mossy * 0.9), steep)
    ob = to_object(bm, "SM_Climb2_Summit", cols, mat_grass)

    rng = random.Random(7)
    clear = lambda x, y: (Vector((x, y)) - POD).length > POD_R + 0.3 and not (abs(x) < 1.5 and y < POD.y)
    bg = bmesh.new()
    gcols = {}
    tufts = 0
    while tufts < 380:
        if tufts % 5 < 3:                                    # 3 in 5 within 7 m of the podium
            a, r = rng.random() * 6.28, rng.uniform(POD_R + 0.3, 7.0)
            x, y = POD.x + math.cos(a) * r, POD.y + math.sin(a) * r
            if not (-SX + 0.5 < x < SX - 0.5 and 0.3 < y < SY - 0.5):
                continue
        else:
            x, y = rng.uniform(-SX + 0.5, SX - 0.5), rng.uniform(0.3, SY - 0.5)
        if not clear(x, y):
            continue
        grass_tuft(bg, gcols, Vector((x, y, summit_h(x, y) - 0.02)), rng.uniform(0.18, 0.32), rng, rng.random() * 0.4)
        tufts += 1
    gr = to_object(bg, "SM_Climb2_Summit_Grass", gcols, mat_leaf, parent=ob)
    bf = bmesh.new()
    fcols = {}
    nfl = 0
    while nfl < 140:
        if rng.random() < 0.6:                               # flowers in little clusters, most round the podium
            a, r = rng.random() * 6.28, rng.uniform(POD_R + 0.6, 7.0)
            cx, cy = POD.x + math.cos(a) * r, POD.y + math.sin(a) * r
            if not (-SX + 1 < cx < SX - 1 and 0.6 < cy < SY - 1):
                continue
        else:
            cx, cy = rng.uniform(-SX + 1, SX - 1), rng.uniform(0.6, SY - 1)
        if not clear(cx, cy):
            continue
        kind = rng.choice(("orange", "orange", "white", "white", "blue", "yellow"))
        for s in range(rng.randint(8, 13)):                   # a real cluster: one kind, close together
            a_, r_ = rng.random() * 6.28, 0.55 * math.sqrt(rng.random())
            x, y = cx + math.cos(a_) * r_, cy + math.sin(a_) * r_
            if not clear(x, y):
                continue
            big = 1.6 if kind == "orange" else 1.0             # ref9's big orange lilies
            at = Vector((x, y, summit_h(x, y) + rng.uniform(0.12, 0.22) * big))
            fn, fs = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.5, 0.0), 1)).normalized(), rng.uniform(0.06, 0.1) * big
            tube(bf, fcols, [at - Vector((0, 0, at.z - summit_h(x, y) + 0.03)), at + fn * (fs * 0.25)], 0.008, 0.001, (0.30, 0.48, 0.14), sides=3)
            flower(bf, fcols, at, fn, fs, kind, rng)                  # (the stalk ends in the flower's middle vertex: touching)
            nfl += 1
    fl = to_object(bf, "SM_Climb2_Summit_Flowers", fcols, mat_leaf, parent=ob)
    bp = bmesh.new()                                         # ferns and big leaves round the edges (ref9)
    pcols = {}
    placed = []
    tries = 0
    while len(placed) < 15 and tries < 2000:
        tries += 1
        x, y = rng.uniform(-SX + 0.8, SX - 0.8), rng.uniform(1.0, SY - 1.0)
        if not clear(x, y) or (Vector((x, y)) - POD).length < POD_R + 1.2 or abs(x) < 3.0 and y < 9.0:
            continue
        if any((Vector((x, y)) - q).length < 1.4 for q in placed):
            continue
        placed.append(Vector((x, y)))
        at = Vector((x, y, summit_h(x, y)))
        if rng.random() < 0.65:                              # a clump of 2-3 ferns
            for t in range(rng.choice((2, 3))):
                o = Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), 0)) if t else Vector()
                fern(bp, pcols, Vector((x + o.x, y + o.y, summit_h(x + o.x, y + o.y))), rng.uniform(0.4, 0.7), rng)
        else:
            for t in range(3):
                ang = rng.random() * 6.28
                big_leaf(bp, pcols, at + Vector((math.cos(ang) * 0.05, math.sin(ang) * 0.05, 0)),
                         Vector((math.cos(ang) * 0.6, math.sin(ang) * 0.6, 0.6)).normalized(), rng.uniform(0.5, 0.75), rng)
    pf = to_object(bp, "SM_Climb2_Summit_Plants", pcols, mat_leaf, parent=ob)
    br = bmesh.new()
    rcols = {}
    for (x, y, r) in ((-9.5, 13.0, 1.4), (10.0, 12.0, 1.1), (-10.5, 4.5, 0.8), (8.6, 14.5, 0.9),
                      (-4.6, 8.2, 0.45), (4.9, 9.6, 0.38), (-3.4, 12.6, 0.55), (5.6, 4.2, 0.32), (-6.5, 5.0, 0.4),
                      (3.0, 13.2, 0.3)):
        ret = bmesh.ops.create_icosphere(br, subdivisions=2, radius=r)
        for v in ret["verts"]:
            d = v.co.normalized()
            v.co = v.co * (1.0 + 0.18 * nz3(d.x * 1.6 + x, d.y * 1.6, d.z * 1.6)) * Vector((1.0, 0.9, 0.7))
            v.co += Vector((x, y, summit_h(x, y) + r * 0.25))
    bmesh.ops.recalc_face_normals(br, faces=br.faces)
    br.normal_update()
    for v in br.verts:
        moss = smooth01((v.normal.z - 0.1) / 0.4)
        rcols[v] = mix3(mix3((0.46, 0.40, 0.32), (0.72, 0.64, 0.52), v.normal.z * 0.5 + 0.5), (0.40, 0.62, 0.14), moss)
    rk = to_object(br, "SM_Climb2_Summit_Rocks", rcols, bpy.data.materials["M_Climb2_Ledge"], parent=ob)
    pod, podpl = podium(bpy.data.materials["M_Climb2_Ledge"], mat_leaf)
    pod.parent = ob
    kids = [gr, fl, pf, rk, pod, podpl]
    spot = bpy.data.objects.new("Podium_Spot", None)
    spot.empty_display_type = 'ARROWS'
    spot.location = (POD.x, POD.y, 0.0)
    bpy.context.scene.collection.objects.link(spot)
    spot.parent = ob
    kids.append(spot)
    for (place, x, h) in PODIUM:                             # where each climber stands (the top of each step)
        e = bpy.data.objects.new(f"Podium_{place}", None)
        e.empty_display_type = 'PLAIN_AXES'
        e.location = (x, POD.y, h)
        bpy.context.scene.collection.objects.link(e)
        e.parent = ob
        kids.append(e)
    e = bpy.data.objects.new("Podium_4", None)               # 4th: on the grass beside the steps, toward the drop
    e.empty_display_type = 'PLAIN_AXES'
    e.location = (0.55, POD.y - 1.5, 0.0)
    bpy.context.scene.collection.objects.link(e)
    e.parent = ob
    kids.append(e)
    return ob, kids


# ---------------------------------------------------------------- toon paint (Michal: "cartoon with outline"; toon2)
def ledge_paint(k):
    dk, lt, mossamt, top, kinds = ZONE[k]
    xs = np.linspace(-HALF - 0.2, HALF + 0.2, 801)
    sag = np.array([ledge_shape(k, x)[1] for x in xs])
    pal = TB.TOON[k]
    drip = {1: TB.lobes(810, -5, 5, (0.15, 0.35), (0.03, 0.07), (0.02, 0.08)),
            2: TB.lobes(820, -5, 5, (0.10, 0.22), (0.05, 0.11), (0.05, 0.21)),
            3: TB.lobes(830, -5, 5, (0.18, 0.40), (0.03, 0.08), (0.03, 0.12)),
            4: TB.lobes(840, -5, 5, (0.12, 0.28), (0.04, 0.09), (0.03, 0.15)),
            5: TB.lobes(850, -5, 5, (0.03, 0.06), (0.02, 0.04), (0.02, 0.07), tri=True)}[k]
    joints = block_joints(k) if k == 3 else None
    keep = {1: 0.45, 2: 0.62, 3: 0.66, 4: 0.52, 5: 0.42}[k]

    def fn(P, N):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        nz = N[:, 2]
        C = TB.tones(nz - 0.35 * N[:, 0], pal, 0.32, -0.30)
        ink = TB.cracks(P, N, 0.5, 0.011, keep, 40 + k)
        if k == 3:                                           # the cut joints: ink lines
            jt = np.zeros(len(x), bool)
            topm = (z > -0.035) & (y < 0.0) & (y > -0.9)
            for j in joints[0]:
                jt |= topm & (np.abs(x - j) < 0.012)
            jt |= topm & (np.abs(y + 0.5) < 0.010)
            fr = y < -0.9
            jt |= fr & (np.abs(z + 0.205) < 0.010)
            for c, js in enumerate(joints):
                band = (z > -0.205) if c == 0 else (z < -0.205)
                for j in js:
                    jt |= fr & band & (np.abs(x - j) < 0.012) & (z > -0.40) & (z < -0.01)
            ink |= jt
        C[ink] = TB.INK
        if k == 4:                                           # wet streaks down the front
            ph = (x * 5.0 + 0.25 * np.sin(z * 9.0 + x)) % 1.0
            st = (np.abs(ph - 0.5) < 0.035) & (N[:, 1] < -0.4) & (TB.vnoise(np.c_[x * 1.5, z * 0.8, x * 0 + 3.3], 44) > 0.45)
            C[st] = TB.WET
        s = np.interp(x, xs, sag)
        depth = z - (-0.06 + s - drip(x))
        upf = nz > 0.55
        patch = TB.fbm(np.c_[x * 0.55, y * 0.0 + k, x * 0.0 + 0.7], 60 + k)
        tpatch = TB.fbm(np.c_[x * 1.1, y * 1.1, x * 0.0 + 2.1], 70 + k)
        if k == 2:                                           # one thick cap over the whole lip
            C = TB.moss_paint(C, depth > 0, depth, upf)
        elif k == 4:                                         # moss shelves in stretches, patches on the top
            C = TB.moss_paint(C, ((depth > 0) & (patch > 0.47)) | (upf & (tpatch > 0.56) & (depth > 0)), depth, upf)
        elif k == 3:                                         # flagstones on top, moss now and then
            C = TB.moss_paint(C, ((depth > 0) & (patch > 0.55)) | (upf & (tpatch > 0.62) & (depth > 0)), depth, upf)
        elif k == 1:                                         # earth on top, a little moss over the rim
            earth = np.where((TB.vnoise(np.c_[x * 2.5, y * 2.5, x * 0 + 1.0], 81) > 0.55)[:, None],
                             np.array((0.52, 0.34, 0.18)), np.array((0.64, 0.44, 0.24)))
            C = np.where((upf & (depth > 0.03))[:, None], earth, C)
            C = TB.moss_paint(C, (depth > 0) & ~(upf & (depth > 0.03)) & (patch > 0.5), depth, upf)
        else:                                                # grass on top, a zig-zag fringe over the rim
            C = TB.moss_paint(C, depth > 0, depth, upf, greens=(TB.GRASS_LT, TB.GRASS_DK, TB.GRASS_RIM))
        return C
    return fn


def summit_paint():
    drip = TB.lobes(900, -SX - 1, SX + 1, (0.10, 0.28), (0.05, 0.12), (0.03, 0.18))
    sun = np.array((0.80, 0.89, 0.40))

    def fn(P, N):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        nz = N[:, 2]
        C = TB.tones(nz - 0.35 * N[:, 0], TB.TOON["tan"], 0.35, -0.30)
        C[TB.cracks(P, N, 0.55, 0.012, 0.45, 91)] = TB.INK
        depth = np.where(y > -0.32, 9.0, z - (-0.14 - drip(x)))   # (the plateau itself is all grass; the lip: rock under drips)
        C = TB.moss_paint(C, depth > 0, depth, nz > 0.6, greens=(TB.GRASS_LT, TB.GRASS_DK, TB.GRASS_RIM))
        f = TB.fbm(np.c_[x * 0.21, y * 0.21, x * 0 + 1.3], 11) + 0.10 * (TB.vnoise(np.c_[x * 2.4, y * 2.4, x * 0 + 5], 12) - 0.5)
        f2 = TB.fbm(np.c_[x * 0.33, y * 0.33, x * 0 + 7.7], 13) + 0.08 * (TB.vnoise(np.c_[x * 3.1, y * 3.1, x * 0 + 2], 14) - 0.5)
        g = np.where((f > 0.60)[:, None], np.array((0.49, 0.72, 0.22)), TB.GRASS_LT)   # a slightly deeper green in patches
        g = np.where((f2 > 0.68)[:, None], sun, g)
        return np.where(((nz > 0.6) & (depth > 0))[:, None], g, C)
    return fn


def podium_paint():
    pal = TB.TOON["tan"]
    dr = {place: (TB.lobes(910 + place, x - 1, x + 1, (0.09, 0.2), (0.04, 0.08), (0.03, 0.16)),
                  TB.lobes(920 + place, -1, 1, (0.09, 0.2), (0.04, 0.08), (0.03, 0.16))) for (place, x, h) in PODIUM}

    def fn(P, N):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        C = TB.tones(0.55 * N[:, 2] + 0.45 * N[:, 1] - 0.35 * N[:, 0], pal, 0.42, 0.02)
        C[TB.cracks(P, N, 0.30, 0.009, 0.48, 95)] = TB.INK
        bx = np.array([t[1] for t in PODIUM])
        bi = np.argmin(np.abs(x[:, None] - bx[None, :]), 1)
        hh = np.array([t[2] for t in PODIUM])[bi]
        side = np.abs(N[:, 0]) > np.abs(N[:, 1])
        d = np.zeros(len(x))
        for i, (place, xb, h) in enumerate(PODIUM):
            m = bi == i
            fx, fy = dr[place]
            d[m] = np.where(side[m], fy(y[m] - POD.y + 0.37 * np.sign(x[m] - xb)), fx(x[m]))
        depth = z - (hh - 0.17 - d)
        return TB.moss_paint(C, depth > 0, depth, N[:, 2] > 0.6)
    return fn


def rocks_paint():
    def fn(P, N):
        nz = N[:, 2]
        C = TB.tones(nz - 0.35 * N[:, 0], TB.TOON["tan"], 0.35, -0.25)
        C[TB.cracks(P, N, 0.4, 0.010, 0.5, 97)] = TB.INK
        m = nz + 0.25 * (TB.vnoise(P * 3.0, 98) - 0.5)
        return TB.moss_paint(C, m > 0.42, (m - 0.42) * 0.6, nz > 0.8)
    return fn


def toon_plants(ob):
    """the leaves, grass and flowers: brighter, more saturated cartoon colours (still vertex colour)"""
    ca = ob.data.color_attributes.get("Col")
    if not ca:
        return
    a = np.empty(len(ca.data) * 4, np.float32)
    ca.data.foreach_get("color", a)
    a = a.reshape(-1, 4)
    c = np.where(a[:, :3] <= 0.0031308, a[:, :3] * 12.92, 1.055 * np.power(np.clip(a[:, :3], 0, None), 1 / 2.4) - 0.055)
    l = c.mean(1, keepdims=True)
    c = np.clip((l + (c - l) * 1.35) * 1.06, 0, 1)
    a[:, :3] = np.where(c <= 0.04045, c / 12.92, np.power((c + 0.055) / 1.055, 2.4))
    ca.data.foreach_set("color", a.ravel())



def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                              export_materials='EXPORT', export_extras=True, export_image_format='AUTO',
                              export_cameras=False, export_lights=False, export_vertex_color='MATERIAL', export_normals=True)
    import glb_bytecolors                     # vertex colours as normalized unsigned bytes: about half the file
    print("BYTECOLORS", os.path.basename(path), glb_bytecolors.convert(path))


def tris(o):
    if o.type != 'MESH':
        return 0
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    rock = vc_mat("M_Climb2_Ledge", 0.84)
    grassm = vc_mat("M_Climb2_Grass", 0.9)
    leafm = vc_mat("M_Climb2_Leaf", 0.6, double=True)
    leafm["toon"] = 1                                        # (vertex colour, drawn unlit like the rest)
    report = {}
    led = []
    for k in range(1, 6):
        ob, pl = ledge(k, rock, leafm)
        ob.location = (0, 0, (k - 1) * 1.2)                  # display layout only: exported at the origin below
        led += [ob, pl]
        report[ob.name] = {"rock": tris(ob), "plants": tris(pl)}
    sm, kids = summit(grassm, leafm)
    report[sm.name] = {"plateau": tris(sm), **{c.name: tris(c) for c in kids if c.type == 'MESH'}}
    # the toon atlases: UVs packed per atlas, then painted
    import time
    t0 = time.time()
    rocks5 = [o for o in led if o.parent is None]
    TB.smart_uv(rocks5, margin=0.002)
    img, st = TB.bake([(o, ledge_paint(k + 1)) for k, o in enumerate(rocks5)], 2048, "T_Climb2Ledge_Toon", TEXDIR, 520)
    report["atlas_ledge"] = st
    mat = TB.toon_material("M_Climb2_Ledge", img)
    TB.smart_uv([sm], margin=0.003)
    img, st = TB.bake([(sm, summit_paint())], 1024, "T_Climb2Grass_Toon", TEXDIR, 200)
    report["atlas_grass"] = st
    TB.toon_material("M_Climb2_Grass", img)
    pod = next(o for o in kids if o.name == "SM_Climb2_Summit_Podium")
    rk = next(o for o in kids if o.name == "SM_Climb2_Summit_Rocks")
    TB.smart_uv([pod, rk], margin=0.003)
    img, st = TB.bake([(pod, podium_paint()), (rk, rocks_paint())], 1024, "T_Climb2Podium_Toon", TEXDIR, 200)
    report["atlas_podium"] = st
    pm = TB.toon_material("M_Climb2_Podium", img)
    pod.data.materials[0] = pm
    rk.data.materials[0] = pm
    for o in rocks5 + [sm, pod, rk]:
        TB.whiten(o)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.active_material is leafm:
            toon_plants(o)
    report["bake_s"] = round(time.time() - t0, 1)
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
