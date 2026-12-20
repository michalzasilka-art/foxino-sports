"""Mountain Climb props (B3): holds, ledges, ice, ropes, camp, summit. Vertex-coloured, smooth, metres, Z up.

  blender -b --factory-startup -P climb_props.py -- <models_out_dir> [<blend_out>]

climb-holds.glb   SM_Hold_Jug / SM_Hold_Edge / SM_Hold_Sloper (+ Grip_* empties, same spots as the grey kit).
                  The face plane is y=0 (GLB z=0): each hold's base reaches 0.16 m back into the wall, so it never
                  floats over a hollow in the wall tiles.
climb-ledge.glb   SM_Climb_Ledge (rock), SM_Climb_Ledge_Ice (with icicles under it), SM_Climb_Ledge_Snow: same
                  contract as the grey ledge,
                  8 m wide (x -4..4), about 1 m deep, 0.4 m thick, top at the origin; the back reaches 0.2 m into
                  the wall to cover its hollows. The ends are flat, so ledges chain end to end. One over every
                  section joint. SM_Climb_Ledge_Camp: the same but 2.2 m deep and snowy, for the tent.
climb-props.glb   SM_Icicle_Big (hangs from its origin: push the top 5 cm into an overhang or a ledge),
                  SM_Rope_Fixed (4 m, hangs from its origin: swing it there in the wind), SM_Rope_Coil, SM_Anchor,
                  SM_Tent, SM_Backpack.
climb-summit.glb  SM_Summit_Flag (pole + cloth on 5 bones, clip "flag_wave" 1 s loop), SM_Summit_Ridge (4 m module,
                  chains along x, walk along its crest at z=0), SM_Summit_Cairn.
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "//"
BLEND = argv[1] if len(argv) > 1 else ""


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mix3(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def srgb(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def pnoise(x, period, y, z=0.0, f=1.0):
    """noise that repeats along x every `period` metres (colours of modules that chain end to end)"""
    a = 2 * math.pi * x / period
    r = period * f / (2 * math.pi)
    return noise.noise(Vector((r * math.cos(a), r * math.sin(a), y * f + z)))


def end_env(x, half, w):
    """1 in the middle, 0 (and flat) within w of both ends: modules chain without a step"""
    return smooth01((x + half - w) / w) * smooth01((half - x - w) / w) if half - abs(x) > w else 0.0


# ---------------------------------------------------------------- materials and finishing
MATS = {}


def vc_mat(name, rough, double=False, emit=None):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(emit), 1.0)
        b.inputs["Emission Strength"].default_value = 0.12
    m.use_backface_culling = not double
    MATS[name] = m
    return m


def end_normals(me, half):
    """Modules that chain along x: give the vertices on both end rings the normal of the ring itself
    (perpendicular to x), so two modules side by side shade as one piece."""
    me.calc_loop_triangles() if hasattr(me, "calc_loop_triangles") else None
    nrm = [v.normal.copy() for v in me.vertices]
    end = {v.index for v in me.vertices if abs(abs(v.co.x) - half) < 1e-4}
    nb = {i: [] for i in end}
    for e in me.edges:
        a, b = e.vertices
        if a in end and b in end:
            nb[a].append(b)
            nb[b].append(a)
    X = Vector((1, 0, 0))
    for i in end:
        if len(nb[i]) < 1 or abs(nrm[i].x) > 0.9:            # skip end-cap verts (they face along x)
            continue
        pts = [me.vertices[j].co for j in nb[i]]
        t = (pts[-1] - pts[0]) if len(pts) > 1 else (pts[0] - me.vertices[i].co)
        t.x = 0.0
        n = X.cross(t).normalized()
        o = Vector((0.0, nrm[i].y, nrm[i].z))
        if n.dot(o) < 0:
            n = -n
        nrm[i] = n
    me.normals_split_custom_set_from_vertices(nrm)


def finish(bm, name, colfn, mat, recalc=True, colidx=None, chain_half=None, split_at=None, colfn2=None, mat2=None):
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if chain_half:
        end_normals(me, chain_half)
    ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        if split_at is not None and v.index >= split_at:
            c = colfn2(v.co, v.normal)
        else:
            c = colidx(v.index) if colidx else colfn(v.co, v.normal)
        ca.data[v.index].color = (*srgb(c), 1.0)
    me.materials.append(mat)
    if mat2:
        me.materials.append(mat2)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob


def empty(name, parent, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.empty_display_type = 'SPHERE'
    e.empty_display_size = 0.02
    e.parent = parent
    e.location = loc
    return e


TUBE_UV = []          # (station, side, sides) for each vertex the tubes make, in creation order


def tube(bm, pts, radius, sides=8, caps=True, rfn=None, closed=False):
    """a smooth tube along pts (list of Vector); returns rings"""
    rings = []
    n = len(pts)
    prev_a = None
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        else:
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if prev_a is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            a = t.cross(ref).normalized()
        else:
            a = (prev_a - t * prev_a.dot(t)).normalized()
        b = t.cross(a).normalized()
        prev_a = a
        r = rfn(i / (n - 1)) if rfn else radius
        ring = []
        for k in range(sides):
            ring.append(bm.verts.new(p + r * (math.cos(2 * math.pi * k / sides) * a + math.sin(2 * math.pi * k / sides) * b)))
            TUBE_UV.append((i, k, sides))
        rings.append(ring)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(sides):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % sides], rings[j][(k + 1) % sides], rings[j][k]))
    if caps and not closed:
        for ring in (rings[0], rings[-1]):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
            TUBE_UV.append((0, 0, sides))
            for k in range(sides):
                bm.faces.new((ring[k], ring[(k + 1) % sides], c))
    return rings


# ---------------------------------------------------------------- holds
HOLD_C = (0.80, 0.66, 0.48)
CHALK = (0.93, 0.91, 0.86)


def knob(name, rx, ry, rz, cy, lean, grip, seed):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    back = 0.16 - cy                                  # the back reaches y = +0.16 (into the wall)
    for v in bm.verts:
        x, y, z = v.co
        if y > 0:                                     # back half: a tapered root into the rock
            k = y
            y = k * back
            x *= 1.0 - 0.25 * k
            z *= 1.0 - 0.25 * k
            v.co = Vector((x * rx, y + cy, z * rz))
        else:
            yy = y * ry - lean * ry * max(0.0, z)      # the top leans out: an incut lip for the fingers
            v.co = Vector((x * rx, yy + cy, z * rz))
        n = noise.noise(Vector((v.co.x * 18 + seed, v.co.y * 18, v.co.z * 18)))
        v.co += v.co.normalized() * 0.004 * n if v.co.length > 1e-6 else Vector()
    g = Vector(grip)

    def col(co, nrm):
        c = mix3((0.52, 0.42, 0.32), HOLD_C, smooth01((0.12 - co.y) / 0.16))
        chalk = smooth01((0.07 - (co - g).length) / 0.05)
        return mix3(c, CHALK, 0.8 * chalk)
    return finish(bm, name, col, vc_mat("M_Climb_Hold", 0.72))


def edge_hold(name, grip):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.26, 0.23, 0.07), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0.045, 0), verts=bm.verts)      # y from -0.07 to +0.16
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.022, segments=3, profile=0.5, affect='EDGES')
    for v in bm.verts:                                                # taper the root
        if v.co.y > 0:
            k = v.co.y / 0.16
            v.co.x *= 1 - 0.2 * k
    g = Vector(grip)

    def col(co, nrm):
        c = mix3((0.52, 0.42, 0.32), HOLD_C, smooth01((0.12 - co.y) / 0.16))
        return mix3(c, CHALK, 0.8 * smooth01((0.06 - (co - g).length) / 0.05) * smooth01(nrm.z))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return finish(bm, name, col, vc_mat("M_Climb_Hold", 0.72))


# ---------------------------------------------------------------- ledges
LEDGE_PROFILE = [(0.20, 0.0), (-0.20, 0.0), (-0.50, -0.005), (-0.72, -0.018), (-0.86, -0.04), (-0.95, -0.08),
                 (-0.99, -0.13), (-0.99, -0.19), (-0.95, -0.25), (-0.87, -0.31), (-0.74, -0.36), (-0.52, -0.39),
                 (-0.20, -0.40), (0.20, -0.40)]


def ledge(name, kind, depth=1.0, icicles=False):
    bm = bmesh.new()
    nx = 56
    half = 4.0
    stations = []
    for i in range(nx + 1):
        x = -half + 2 * half * i / nx
        env = end_env(x, half, 0.4)
        lip = 0.13 * env * noise.noise(Vector((x * 0.55, 3.3, 1.1))) + 0.04 * env * noise.noise(Vector((x * 1.7, 1.3, 4.1)))
        sag = 0.03 * env * noise.noise(Vector((x * 1.1, 7.7, 2.2)))
        thick = 1.0 + 0.28 * env * noise.noise(Vector((x * 0.7, 5.5, 8.8)))
        ring = []
        for (y, z) in LEDGE_PROFILE:
            if y < -0.2:
                y = -0.2 + (y + 0.2) * (depth - 0.2) / 0.8          # stretch the shelf, keep the nose
            front = smooth01((-y - 0.3 * depth) / 0.5)
            yy = y + lip * front
            zz = z + sag * front * (1.0 if z > -0.05 else 0.4)
            if z < -0.05:
                zz = -0.05 + (zz + 0.05) * thick                    # the underside bulges and thins
            if kind != "rock" and z > -0.05 and y < 0.15:     # a soft snow cap with a rounded front
                zz += 0.06 * smooth01((0.15 - y) / 0.3) * (1 - 0.6 * smooth01((-y - depth + 0.2) / 0.15))
            ring.append(bm.verts.new((x, yy, zz)))
        stations.append(ring)
    m = len(LEDGE_PROFILE)
    for i in range(nx):
        for j in range(m):
            a, b = stations[i][j], stations[i][(j + 1) % m]
            c, d = stations[i + 1][(j + 1) % m], stations[i + 1][j]
            bm.faces.new((a, b, c, d))
    for ring in (stations[0], stations[-1]):                # end caps on their own verts: flat-shaded ends
        bm.faces.new([bm.verts.new(v.co) for v in ring])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])

    def col(co, nrm):
        rock = mix3((0.30, 0.31, 0.36), (0.56, 0.55, 0.56), smooth01(nrm.z * 0.5 + 0.5))
        if kind == "rock":
            moss = smooth01((nrm.z - 0.6) / 0.3) * smooth01(pnoise(co.x, 8.0, co.y, 4.0, 1.5) * 2 + 0.3)
            top = mix3((0.62, 0.58, 0.52), (0.40, 0.55, 0.24), 0.8 * moss)
            return mix3(rock, top, smooth01((nrm.z - 0.4) / 0.4))
        snow = smooth01((nrm.z - 0.25) / 0.35) if kind == "ice" else smooth01((nrm.z + 0.2) / 0.5)
        if kind == "ice":
            rock = mix3(rock, (0.36, 0.52, 0.68), 0.35)
        return mix3(rock, (0.93, 0.96, 1.0), snow)
    if not icicles:
        return finish(bm, name, col, vc_mat("M_Climb_Ledge", 0.75), chain_half=half)
    from mathutils.bvhtree import BVHTree
    bm.verts.index_update()
    n_ledge = len(bm.verts)
    tree = BVHTree.FromBMesh(bm)
    rng = random.Random(4)
    x = -3.8
    while x < 3.8:
        y = rng.uniform(-0.86, -0.62)
        hit = tree.ray_cast(Vector((x, y, -1.5)), Vector((0, 0, 1)))
        if hit[0] is not None:
            top = hit[0].z + 0.05                                 # 5 cm up inside the ledge: attached
            length = rng.uniform(0.18, 0.55) * (0.6 + 0.4 * abs(math.sin(x * 2.1))) + 0.05
            before = set(bm.faces)
            icicle(bm, x, y, top, length, rng.uniform(0.028, 0.05), rng)
            for f in bm.faces:
                if f not in before:
                    f.material_index = 1
        x += rng.uniform(0.24, 0.36)
    return finish(bm, name, col, vc_mat("M_Climb_Ledge", 0.75), chain_half=half, split_at=n_ledge, colfn2=ice_col,
                  mat2=vc_mat("M_Climb_Ice", 0.15, emit=(0.55, 0.80, 1.0)))


# ---------------------------------------------------------------- ice
ICE_C = ((0.52, 0.80, 0.96), (0.86, 0.95, 1.0))


def icicle(bm, x, y, top, length, r, rng, segs=4, sides=7):
    rings = []
    bend = Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 0))
    for s in range(segs):
        k = s / segs
        rr = r * (1 - k) ** 0.8
        c = Vector((x, y, top - length * k)) + bend * k * k
        rings.append([bm.verts.new(c + Vector((rr * math.cos(2 * math.pi * q / sides), rr * math.sin(2 * math.pi * q / sides), 0)))
                      for q in range(sides)])
    tip = bm.verts.new(Vector((x, y, top - length)) + bend)
    for s in range(segs - 1):
        for q in range(sides):
            bm.faces.new((rings[s][q], rings[s][(q + 1) % sides], rings[s + 1][(q + 1) % sides], rings[s + 1][q]))
    for q in range(sides):
        bm.faces.new((rings[-1][q], rings[-1][(q + 1) % sides], tip))
    c = bm.verts.new(Vector((x, y, top)))
    for q in range(sides):
        bm.faces.new((rings[0][(q + 1) % sides], rings[0][q], c))


def ice_col(co, nrm):
    return mix3(ICE_C[0], ICE_C[1], smooth01(nrm.z * 0.6 + 0.3))


def icicle_big():
    bm = bmesh.new()
    rng = random.Random(9)
    icicle(bm, 0, 0, 0, 1.1, 0.11, rng, segs=8, sides=12)
    return finish(bm, "SM_Icicle_Big", ice_col, vc_mat("M_Climb_Ice", 0.15, emit=(0.55, 0.80, 1.0)))


# ---------------------------------------------------------------- ropes and anchor
ROPE_A, ROPE_B = (0.92, 0.22, 0.20), (0.98, 0.86, 0.30)


def rope_colidx(params, twist):
    def col(i):
        st, k, sides = params[i]
        w = 0.5 + 0.5 * math.sin(2 * (2 * math.pi * k / sides) + st * twist)     # two helical stripes
        return mix3(ROPE_A, ROPE_B, smooth01((w - 0.6) / 0.25))
    return col


def rope_fixed():
    pts = []
    n = 48
    for i in range(n + 1):
        k = i / n
        pts.append(Vector((0.06 * math.sin(k * 5.0) * k, -0.03 - 0.05 * math.sin(k * math.pi), -4.0 * k)))
    bm = bmesh.new()
    TUBE_UV.clear()
    tube(bm, pts, 0.017, sides=8)
    return finish(bm, "SM_Rope_Fixed", None, vc_mat("M_Climb_Rope", 0.8), colidx=rope_colidx(list(TUBE_UV), 0.9))


def rope_coil():
    pts = []
    turns = 4.5
    n = 96
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        k = i / n
        r = 0.19 - 0.035 * k + 0.01 * math.sin(a * 1.5)                      # loops a little inside each other
        pts.append(Vector((r * math.cos(a), 0.85 * r * math.sin(a), 0.017 + 0.05 * k + 0.008 * math.sin(a * 0.5))))
    bm = bmesh.new()
    TUBE_UV.clear()
    tube(bm, pts, 0.017, sides=6)
    return finish(bm, "SM_Rope_Coil", None, vc_mat("M_Climb_Rope", 0.8), colidx=rope_colidx(list(TUBE_UV), 0.9))


def anchor():
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.05, 0.016, 0.09), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, -0.008, 0), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.005, segments=2, profile=0.5, affect='EDGES')
    pts = [Vector((0.026 * math.cos(a), -0.019, -0.05 + 0.026 * math.sin(a))) for a in
           [2 * math.pi * i / 16 for i in range(16)]]
    tube(bm, pts, 0.006, sides=6, closed=True)                 # the ring rests on the plate (3 mm into it)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return finish(bm, "SM_Anchor", lambda co, n: (0.62, 0.64, 0.68), vc_mat("M_Climb_Metal", 0.35), recalc=True)


# ---------------------------------------------------------------- camp
def tent():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0)
    for v in list(bm.verts):
        if v.co.z < -1e-4:
            v.co.z = 0.0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    for v in bm.verts:
        x, y, z = v.co
        r = math.hypot(x, y)
        a = math.atan2(y, x)
        pole = max(math.exp(-((math.sin(a - math.pi / 4)) * 3.5) ** 2), math.exp(-((math.sin(a + math.pi / 4)) * 3.5) ** 2))
        bulge = 1.0 + 0.05 * pole - 0.04 * (1 - pole) * math.sin(math.pi * min(1.0, z))
        v.co = Vector((x * 0.85 * bulge, y * 0.68 * bulge, z * 0.95 * (1 + 0.03 * pole)))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])

    def col(co, nrm):
        if co.z < 0.02:
            return (0.30, 0.32, 0.38)
        a = math.atan2(co.y / 0.68, co.x / 0.85)
        pole = max(math.exp(-((math.sin(a - math.pi / 4)) * 6) ** 2), math.exp(-((math.sin(a + math.pi / 4)) * 6) ** 2))
        c = (0.96, 0.50, 0.14)
        c = mix3(c, (0.36, 0.40, 0.52), smooth01((0.16 - co.z) / 0.06))              # grey groundsheet band
        door = smooth01((0.30 - math.hypot(co.x / 0.85 * 1.6, (co.z - 0.38) / 0.95 * 1.25)) / 0.05) * smooth01(-co.y / 0.3)
        c = mix3(c, (0.80, 0.34, 0.10), door)
        return mix3(c, (0.30, 0.32, 0.40), 0.85 * pole)
    return finish(bm, "SM_Tent", col, vc_mat("M_Climb_Tent", 0.62))


def backpack():
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=4, use_grid_fill=True)
    for v in bm.verts:                       # superellipsoid: soft rounded box
        x, y, z = v.co * 2
        p = 4.0
        n = (abs(x) ** p + abs(y) ** p + abs(z) ** p) ** (1 / p)
        q = Vector((x, y, z)) / max(n, 1e-6)
        v.co = Vector((q.x * 0.17, q.y * 0.12, q.z * 0.25 + 0.25))
        if v.co.z > 0.42:                    # the lid puffs up a little
            v.co.z += 0.03 * smooth01((v.co.z - 0.42) / 0.08)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])

    def col(co, nrm):
        c = (0.20, 0.42, 0.78)
        c = mix3(c, (0.96, 0.52, 0.16), smooth01((co.z - 0.40) / 0.03))             # orange lid
        strap = smooth01((0.02 - abs(abs(co.x) - 0.08)) / 0.01) * smooth01(co.y / 0.04)  # straps on the back
        pocket = smooth01((0.10 - abs(co.x)) / 0.01) * smooth01((0.22 - abs(co.z - 0.2)) / 0.01) * smooth01((-co.y - 0.09) / 0.02)
        c = mix3(c, (0.15, 0.30, 0.58), pocket)
        return mix3(c, (0.22, 0.22, 0.28), strap)
    return finish(bm, "SM_Backpack", col, vc_mat("M_Climb_Camp", 0.65))


# ---------------------------------------------------------------- summit
def ridge():
    bm = bmesh.new()
    nx, ny = 24, 24
    half = 2.0
    grid = []
    for i in range(nx + 1):
        x = -half + 2 * half * i / nx
        env = end_env(x, half, 0.5)
        row = []
        for j in range(ny + 1):
            y = -2.4 + 4.8 * j / ny
            crest = -3.0 * smooth01((abs(y) - 0.45) / 1.95) ** 1.1                     # 0.9 m walkway on top
            bump = env * (0.16 * noise.noise(Vector((x * 0.7, y * 0.7, 5.0))) + 0.05 * noise.noise(Vector((x * 1.8, y * 1.8, 9.0))))
            bump *= smooth01((abs(y) - 0.5) / 0.4)                                     # keep the path smooth
            row.append(bm.verts.new((x, y, crest + bump)))
        grid.append(row)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    def col(co, nrm):
        rock = smooth01((0.80 - nrm.z) / 0.22) * smooth01(pnoise(co.x, 4.0, co.y, 2.0, 0.7) * 1.8 + 0.5)
        snow = mix3((0.78, 0.85, 0.95), (0.95, 0.97, 1.0), smooth01(nrm.z))
        return mix3(snow, (0.40, 0.43, 0.52), 0.8 * rock)
    return finish(bm, "SM_Summit_Ridge", col, vc_mat("M_Climb_Snow", 0.82), chain_half=half)


def cairn():
    bm = bmesh.new()
    rng = random.Random(3)
    stones = [(0, 0, 0.12, 0.32, 0.26, 0.13), (0.05, -0.02, 0.33, 0.24, 0.2, 0.1), (-0.02, 0.02, 0.5, 0.17, 0.15, 0.08),
              (0.01, 0.0, 0.63, 0.11, 0.1, 0.06)]
    for (x, y, z, rx, ry, rz) in stones:
        g = bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=1.0)
        for v in g["verts"]:
            n = 1 + 0.12 * noise.noise(v.co * 2.3 + Vector((x * 9, y * 9, z * 9)))
            v.co = Vector((x + v.co.x * rx * n, y + v.co.y * ry * n, z + v.co.z * rz * n))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])

    def col(co, nrm):
        return mix3(mix3((0.36, 0.39, 0.48), (0.56, 0.58, 0.66), smooth01(nrm.z * 0.5 + 0.5)), (0.94, 0.96, 1.0),
                    smooth01((nrm.z - 0.55) / 0.3))
    return finish(bm, "SM_Summit_Cairn", col, vc_mat("M_Climb_Ledge", 0.75))


FLAG_W, FLAG_H, POLE_H = 0.9, 0.56, 2.0


def flag():
    # armature: root at the pole, 4 bones along the cloth (+x)
    arm_data = bpy.data.armatures.new("SM_Summit_Flag_Rig")
    arm = bpy.data.objects.new("SM_Summit_Flag", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    root = arm_data.edit_bones.new("Flag_Root")
    root.head, root.tail = (0, 0, 0), (0, 0, 0.3)
    prev = root
    seg = FLAG_W / 4
    ztop = POLE_H - 0.06
    zmid = ztop - FLAG_H / 2
    names = []
    for i in range(4):
        b = arm_data.edit_bones.new(f"Flag_{i + 1}")
        b.head = (0.03 + seg * i, 0, zmid)
        b.tail = (0.03 + seg * (i + 1), 0, zmid)
        b.roll = 0.0
        b.parent = prev
        b.use_connect = i > 0
        prev = b
        names.append(b.name)
    bpy.ops.object.mode_set(mode='OBJECT')

    # pole (rigid on the root)
    bm = bmesh.new()
    tube(bm, [Vector((0, 0, z)) for z in (0.0, POLE_H * 0.5, POLE_H)], 0.022, sides=12)
    g = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.04)
    bmesh.ops.translate(bm, vec=(0, 0, POLE_H + 0.03), verts=g["verts"])
    pole = finish(bm, "SM_Summit_Flag_Pole", lambda co, n: (0.94, 0.80, 0.30) if co.z > POLE_H else (0.70, 0.72, 0.78),
                  vc_mat("M_Climb_Metal", 0.35))
    # cloth: a plain two-colour pennant, no symbol
    bm = bmesh.new()
    nu, nv = 12, 6
    vv = []
    for i in range(nu + 1):
        row = []
        x = 0.03 + FLAG_W * i / nu
        taper = 1.0 - 0.45 * (i / nu)                       # a swallow-free soft pennant: narrower at the tip
        for j in range(nv + 1):
            z = zmid + (j / nv - 0.5) * FLAG_H * taper
            row.append(bm.verts.new((x, 0.0, z)))
        vv.append(row)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vv[i][j], vv[i + 1][j], vv[i + 1][j + 1], vv[i][j + 1]))

    def ccol(co, nrm):
        k = (co.z - zmid) / FLAG_H
        return (0.97, 0.52, 0.14) if k > -0.02 else (0.98, 0.84, 0.32)
    cloth = finish(bm, "SM_Summit_Flag_Cloth", ccol, vc_mat("M_Climb_Flag", 0.7, double=True), recalc=False)
    # skin: the pole on the root, the cloth along the chain
    for ob in (pole, cloth):
        ob.parent = arm
        mod = ob.modifiers.new("Armature", 'ARMATURE')
        mod.object = arm
    vg = pole.vertex_groups.new(name="Flag_Root")
    vg.add(list(range(len(pole.data.vertices))), 1.0, 'REPLACE')
    groups = {n: cloth.vertex_groups.new(name=n) for n in ["Flag_Root"] + names}
    for v in cloth.data.vertices:
        u = (v.co.x - 0.03) / FLAG_W * 4                       # 0..4 along the chain
        ws = {"Flag_Root": max(0.0, 1.0 - u / 0.5)}            # pinned at the pole
        for i, n in enumerate(names):                          # hat weights centred on each bone
            c = i + 0.5
            w = 1.0 if (i == 3 and u >= c) else max(0.0, 1.0 - abs(u - c))
            if i == 0 and u < c:
                w = max(0.0, u / 0.5)
            ws[n] = w
        tot = sum(ws.values())
        for n, w in ws.items():
            if w > 1e-4:
                groups[n].add([v.index], w / tot, 'REPLACE')
    # clip: a travelling wave, 1 s loop (the game speeds it up with the wind)
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = 30, 0, 30
    act = bpy.data.actions.new("flag_wave")
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    for pbn in names:
        arm.pose.bones[pbn].rotation_mode = 'XYZ'
    for f in range(31):
        t = f / 30.0
        for i, pbn in enumerate(names):
            pb = arm.pose.bones[pbn]
            pb.rotation_euler = (0.06 * math.sin(2 * math.pi * (t - 0.2 * i) + 1.0), 0.0,
                                 (0.22 + 0.06 * i) * math.sin(2 * math.pi * (t - 0.22 * i)))
            pb.keyframe_insert("rotation_euler", frame=f)
    return arm, pole, cloth                                    # frame 30 == frame 0: exact loop


# ---------------------------------------------------------------- export
def export(objs, path, anim=False):
    bpy.ops.object.select_all(action='DESELECT')

    def sel(o):
        o.select_set(True)
        for c in o.children:
            sel(c)
    for o in objs:
        sel(o)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True,
                              export_apply=True, export_materials='EXPORT', export_extras=False,
                              export_cameras=False, export_lights=False, export_vertex_color='MATERIAL',
                              export_animations=anim, export_animation_mode='ACTIONS', export_skins=True,
                              export_force_sampling=True, export_def_bones=False)


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    files = {}
    jug = knob("SM_Hold_Jug", 0.11, 0.075, 0.085, -0.035, 0.45, (0.0, -0.075, 0.07), 1.0)
    empty("Grip_Jug", jug, (0.0, -0.075, 0.07))
    edge = edge_hold("SM_Hold_Edge", (0.0, -0.05, 0.035))
    empty("Grip_Edge", edge, (0.0, -0.05, 0.035))
    slo = knob("SM_Hold_Sloper", 0.095, 0.062, 0.072, -0.012, 0.15, (0.0, -0.05, 0.05), 2.0)
    empty("Grip_Sloper", slo, (0.0, -0.05, 0.05))
    files["climb-holds.glb"] = ([jug, edge, slo], False)
    files["climb-ledge.glb"] = ([ledge("SM_Climb_Ledge", "rock"), ledge("SM_Climb_Ledge_Ice", "ice", icicles=True),
                                 ledge("SM_Climb_Ledge_Snow", "snow"), ledge("SM_Climb_Ledge_Camp", "snow", 2.2)], False)
    files["climb-props.glb"] = ([icicle_big(), rope_fixed(), rope_coil(), anchor(), tent(),
                                 backpack()], False)
    arm, pole, cloth = flag()
    files["climb-summit.glb"] = ([arm, ridge(), cairn()], True)
    report = {}
    for fname, (objs, anim) in files.items():
        export(objs, OUT.rstrip("/\\") + "/" + fname, anim)
        r = {}
        for o in objs:
            for x in [o] + list(o.children):
                if x.type == 'MESH':
                    x.data.calc_loop_triangles()
                    r[x.name] = len(x.data.loop_triangles)
        report[fname] = r
    # display layout for the .blend
    x = 0.0
    for fname, (objs, anim) in files.items():
        for o in objs:
            o.location.x = x
            x += 1.2 if "Hold" in o.name or "Anchor" in o.name else 4.5
    if BLEND:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("CLIMB_PROPS", report)


main()
