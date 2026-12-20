"""Jungle Climb holds, v175 "SUNLIT CANYON" (B1, 20 Dec 2026): sports/snow/models/climb/climb2-holds.glb. Run headless:
  blender -b --factory-startup -P sc_build.py -- --out <climb2-holds.glb> [--blend <climb2-holds.blend>]

Brief (CLIMB-JUNGLE-PLAN "v175 SUNLIT CANYON REDO", mood only, our own models): normal holds are angular pale-grey stone
wedges / chips sticking out of sandstone (sides #8f969d, top faces #c9cdd1), a slight smooth bevel; the answer hold stays
the big readable pill as a stone slab (grey rim, cream face) with its gold ring; 7 break pieces in the same stone.
Smooth shading (the bevels carry hardened normals), lit in game: no painted light. One material M_Climb2_Hold,
vertex colours, roughness 0.9, extras {"canyon": true} (no "lowpoly": that flag makes climb.js flatten the shading).

Same nodes, origins and anchors as 0f153e1: everything at the scene root, origin 0; Grip_* and Word_Answer at the same
points; frame x across, y up, z out of the wall (wall face z 0, every hold reaches z -0.12 behind it). <= 200 tris a hold.
"""
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "hd_build.py"), encoding="utf-8").read()
exec(_src[:_src.index("# ------------------------------------------------------------------ one hold")])   # B, outlines, lin, args

COL = {"side": lin("#8f969d"), "top": lin("#c9cdd1"), "face": lin("#efe4c8"), "core": lin("#b4b9be"), "glow": lin("#ffd23a")}
ZONE = {"side": 0, "top": 1, "face": 2, "core": 3, "glow": 4}
UP_TOP, OUT_TOP = 0.45, 0.50                               # "top" = pale: faces turned up (glTF +y) or out of the wall (+z)

MAT = bpy.data.materials.new("M_Climb2_Hold")
_nt = MAT.node_tree
_bs = next(n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED")
_ca = _nt.nodes.new("ShaderNodeVertexColor"); _ca.layer_name = "Col"
_nt.links.new(_ca.outputs["Color"], _bs.inputs["Base Color"])
_bs.inputs["Roughness"].default_value = 0.9
_bs.inputs["Metallic"].default_value = 0.0
MAT.diffuse_color = (*COL["top"], 1)
MAT["canyon"] = True
ROOTC = bpy.data.collections.new("Climb2Holds"); bpy.context.scene.collection.children.link(ROOTC)


def coll(cname):
    c = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
    if c.name not in ROOTC.children:
        ROOTC.children.link(c)
    return c


def paint(me, zone_of_poly):
    attr = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for p in me.polygons:
        col = (*COL[zone_of_poly(p)], 1.0)
        for li in p.loop_indices:
            attr.data[li].color = col


def box_uv(bm):
    bm.normal_update()
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        for l in f.loops:
            co = l.vert.co
            uv = (co.y, co.z) if ax == 0 else ((co.x, co.z) if ax == 1 else (co.x, co.y))
            l[uvl].uv = (uv[0] * 2 + 0.5, uv[1] * 2 + 0.5)


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ------------------------------------------------------------------ stone wedges (the six normal holds)
def wedge(name, foot, front, D, seed, bevel=0.0065):
    """foot: 2D points on the wall (z 0); front: 2D points of the outer cap at z D (smaller, higher: the top stays near
    level, the underside slopes back to the wall). Convex hull + a point behind the wall, then a 2-segment bevel with
    hardened normals (flat planes, soft rounded edges)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    pts = [B(p.x, p.y, rnd.uniform(-0.003, 0.003)) for p in foot]
    pts += [B(p.x, p.y, D + rnd.uniform(-0.008, 0.008)) for p in front]
    cy = sum(p.y for p in foot) / len(foot)
    pts.append(B(0, cy, -0.12))
    vs = [bm.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(10), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_uv(bm)
    me = bpy.data.meshes.new(name + "_src"); bm.to_mesh(me); bm.free()
    paint(me, lambda p: "top" if (p.normal.z > UP_TOP or -p.normal.y > OUT_TOP) else "side")   # Blender +z = up, -y = out
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(MAT)
    o = bpy.data.objects.new(name, me); coll(name.replace("SM_Hold_", "")).objects.link(o)
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width = bevel; m.segments = 2; m.limit_method = "ANGLE"; m.angle_limit = math.radians(32)
    m.harden_normals = True; m.miter_outer = "MITER_ARC"; m.use_clamp_overlap = True
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.remove(m)
    old = o.data; o.data = new; new.name = name; bpy.data.meshes.remove(old)
    return o                                                 # (quads/n-gons kept: the exporter triangulates, custom normals intact)


def ring(pts2, sx, sy, dx=0.0, dy=0.0, jit=0.0, seed=0):
    rnd = random.Random(seed)
    return [Vector((p.x * sx + dx + rnd.uniform(-jit, jit), p.y * sy + dy + rnd.uniform(-jit, jit))) for p in pts2]


def fit(pts2, x0, x1, y0, y1):
    xs, ys = [p.x for p in pts2], [p.y for p in pts2]
    ax, bx, ay, by = min(xs), max(xs), min(ys), max(ys)
    return [Vector((x0 + (p.x - ax) / (bx - ax) * (x1 - x0), y0 + (p.y - ay) / (by - ay) * (y1 - y0))) for p in pts2]


# (footprints keep the old holds' sizes; the top surface passes the 0f153e1 grip points)
HOLDS = {
    #          footprint outline (N), x range, y range         front cap (N), x range, y range       depth
    "Jug":    (ol_ellipse(1, 0.9, 6), (-0.118, 0.118), (-0.100, 0.086), ol_ellipse(1, 0.8, 4), (-0.082, 0.078), (0.004, 0.071), 0.105),
    "Edge":   (ol_stadium(1, 0.35, 8), (-0.140, 0.140), (-0.046, 0.040), ol_stadium(1, 0.3, 6), (-0.112, 0.106), (0.006, 0.030), 0.078),
    "Sloper": (ol_bean(1, 0.62, 7), (-0.128, 0.128), (-0.078, 0.076), ol_ellipse(1, 0.6, 5), (-0.080, 0.092), (-0.024, 0.036), 0.090),
    "Pinch":  (ol_ellipse(0.55, 1, 7), (-0.057, 0.057), (-0.100, 0.100), ol_ellipse(0.5, 1, 5), (-0.030, 0.034), (-0.055, 0.086), 0.085),
    "Bar":    (ol_stadium(1, 0.33, 8), (-0.160, 0.160), (-0.052, 0.049), ol_stadium(1, 0.3, 6), (-0.128, 0.132), (-0.004, 0.037), 0.082),
    "Crimp":  (ol_rtri(1, 0.3, 6), (-0.076, 0.076), (-0.072, 0.066), ol_rtri(1, 0.35, 5), (-0.044, 0.040), (0.020, 0.050), 0.072),
}
GRIP = {"Jug": (0, 0.076371, 0.0475), "Edge": (0, 0.030345, 0.0342), "Sloper": (0, 0.05868, 0.0418),   # glTF (x, y, z),
        "Pinch": (0, 0.087249, 0.0418), "Bar": (0, 0.040497, 0.0399), "Crimp": (0, 0.056453, 0.038),       # copied from 0f153e1
        "Answer": (0, 0.0784, 0.0475)}
report = {}
for i, (name, (fo, fx, fy, co, cx, cy_, D)) in enumerate(HOLDS.items()):
    foot = ring(fit(centred(fo), fx[0], fx[1], fy[0], fy[1]), 1, 1, jit=0.006, seed=11 + i)
    front = ring(fit(centred(co), cx[0], cx[1], cy_[0], cy_[1]), 1, 1, jit=0.007, seed=31 + i)
    o = wedge("SM_Hold_" + name, foot, front, D, seed=51 + i)
    report[o.name] = tris(o)


def grip(name, cname):
    x, y, z = GRIP[name]
    e = bpy.data.objects.new("Grip_" + name, None); e.empty_display_size = 0.03
    e.location = B(x, y, z); coll(cname).objects.link(e)


for name in HOLDS:
    grip(name, name)


# ------------------------------------------------------------------ the answer slab (same pill, plate top 0.063)
ANS_OL = centred(ol_stadium(0.220, 0.100, 20))             # 0.44 x 0.20 m, as in 0f153e1
ANS_R, ANS_P, ANS_T = 0.050, 0.063, 0.036


def slab(ol, back=-0.12, jit=0.0, seed=0):
    """stone slab: a grey side wall, a pale grey bevelled top border, a raised cream face. Zones: side / top / face."""
    rnd = random.Random(seed)
    n = len(ol); nr = normals2(ol); t = ANS_T
    prof = [(0.0, 0.0, "side"), (0.30 * t, 0.86 * ANS_R, "top"), (1.0 * t, ANS_R, "face"), (1.06 * t, ANS_P, None)]
    bm = bmesh.new()
    rings = []
    for k, (off, w, _) in enumerate(prof):
        rr = []
        for i, p in enumerate(ol):
            j = rnd.uniform(-jit, jit) if k < 2 else 0.0           # rough stone outside, a clean face for the word
            rr.append(bm.verts.new(B(p.x - nr[i].x * (off + j), p.y - nr[i].y * (off + j), w + (rnd.uniform(-jit, jit) * 0.6 if k == 1 else 0))))
        rings.append(rr)
    for b in range(len(prof) - 1):
        A_, C_ = rings[b], rings[b + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A_[i], A_[j], C_[j], C_[i])).material_index = ZONE[prof[b][2]]
    bm.faces.new(rings[-1]).material_index = ZONE["face"]
    bc = bm.verts.new(B(0, 0, back))
    for i in range(n):
        bm.faces.new((rings[0][(i + 1) % n], rings[0][i], bc)).material_index = ZONE["side"]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def finish(name, bm, cname, sharp=48):
    """triangulate, smooth with hard edges above `sharp` degrees, vertex colours from material_index zones"""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(sharp):
            e.smooth = False
    box_uv(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    inv = {v: k for k, v in ZONE.items()}
    paint(me, lambda p: inv[p.material_index])
    for p in me.polygons:
        p.material_index = 0
    me.materials.append(MAT)
    o = bpy.data.objects.new(name, me); coll(cname).objects.link(o)
    return o


o = finish("SM_Hold_Answer", slab(ANS_OL, jit=0.0028, seed=7), "Answer")
report[o.name] = tris(o)
grip("Answer", "Answer")
wa = bpy.data.objects.new("Word_Answer", None); wa.empty_display_size = 0.05
wa.location = B(0, 0, 0.065); coll("Answer").objects.link(wa)

# gold ring round the slab's foot (same shape as 0f153e1)
nr = normals2(ANS_OL)
RING = [(-0.004, -0.006), (0.026, -0.006), (0.024, 0.016), (0.0, 0.020)]
bm = bmesh.new()
rr = [[bm.verts.new(B(p.x + nr[i].x * a, p.y + nr[i].y * a, w)) for i, p in enumerate(ANS_OL)] for a, w in RING]
for k in range(len(RING)):
    A_, C_ = rr[k], rr[(k + 1) % len(RING)]
    for i in range(len(ANS_OL)):
        j = (i + 1) % len(ANS_OL)
        bm.faces.new((A_[i], A_[j], C_[j], C_[i])).material_index = ZONE["glow"]
o = finish("SM_Hold_AnswerRing", bm, "Answer")
report[o.name] = tris(o)


# ------------------------------------------------------------------ break pieces: the slab in seven stone chunks
def cut(bm, co, no):
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if edges:
        before = set(bm.faces)
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        for f in bm.faces:
            if f not in before:
                f.material_index = ZONE["core"]


src_ol = centred(ol_stadium(0.220, 0.100, 10))
cx, cy = 0.035, -0.02
angs = [0.35, 1.45, 2.45, 2.95, 3.55, 4.55, 5.55]
for k in range(len(angs)):
    a0, a1 = angs[k], angs[(k + 1) % len(angs)] + (2 * math.pi if k == len(angs) - 1 else 0)
    bm = slab(src_ol, back=-0.03, jit=0.0028, seed=7)
    for a, sgn in ((a0, 1), (a1, -1)):
        d = Vector((math.cos(a), math.sin(a)))
        nrm2 = Vector((d.y, -d.x)) * sgn
        cut(bm, B(cx, cy, 0), B(nrm2.x, nrm2.y, 0))
    o = finish("SM_HoldBreak_%d" % k, bm, "Break")
    report[o.name] = tris(o)

bpy.context.view_layer.update()
dims = {o.name: [round(x, 3) for x in (o.dimensions.x, o.dimensions.z, o.dimensions.y)] for o in bpy.data.objects if o.type == "MESH"}
if OUT:
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_animations=False, export_extras=True, export_cameras=False, export_lights=False,
                              export_vertex_color="ACTIVE")
    report["_glb_bytes"] = os.path.getsize(OUT)
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
report["_dims_uvw"] = dims
print("@@JSON@@" + json.dumps(report))
