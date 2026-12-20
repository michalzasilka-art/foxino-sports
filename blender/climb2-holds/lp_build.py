"""Jungle Climb holds, v173 LOW-POLY (B1, 19 Dec 2026): sports/snow/models/climb/climb2-holds.glb. Run headless:
  blender -b --factory-startup -P lp_build.py -- --out <climb2-holds.glb> [--blend <climb2-holds.blend>]

Style (CLIMB-JUNGLE-PLAN "v173 LOW-POLY REDO", our own models): chunky faceted holds, flat-shaded (one normal per face),
a royal blue body #2d5bea with a raised white plate #f4f4f0 and two big dark bolt dots. No painted light: the game lights
them. One material M_Climb2_Hold (vertex colours, roughness 0.9, no metal) with extras {"lowpoly": true}
(three.js puts it in material.userData.lowpoly).

Same nodes and frame as before (x across, y up, z out of the wall; wall face z 0; holds reach behind it to z -0.12):
SM_Hold_Jug/_Edge/_Sloper/_Pinch/_Bar/_Crimp (<= 150 tris), SM_Hold_Answer (wide pill 0.44 x 0.20 m, <= 300),
SM_Hold_AnswerRing (yellow foot ring, <= 200), SM_HoldBreak_0..6 (the pill in 7 chunks, <= 80), Grip_<name> empties,
Word_Answer (0, 0, 0.065) on the answer plate.
The outline helpers come from hd_build.py (the toon version, kept for history).
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "hd_build.py"), encoding="utf-8").read()
exec(_src[:_src.index("# ------------------------------------------------------------------ one hold")])   # B, outlines, lin, args

COL = {"rim": lin("#2d5bea"), "pad": lin("#f4f4f0"), "bolt": lin("#2b3242"), "core": lin("#dcd6c8"), "glow": lin("#ffd23a")}
ZONE = {"rim": 0, "pad": 1, "bolt": 2, "core": 3, "glow": 4}


# ------------------------------------------------------------------ one low-poly hold
def lp_hold(outline, R, P, t, back=-0.12, tilt=None):
    """outline: 2D CCW points at the wall foot. R = top of the blue border, P = top of the white plate (P > R: raised).
    Bands: blue side wall, blue sloped bevel, white plate wall; flat white cap; a cone behind the wall face."""
    n = len(outline)
    nr = normals2(outline)
    prof = [(0.0, 0.0, "rim"), (0.30 * t, 0.86 * R, "rim"), (1.0 * t, R, "pad"), (1.06 * t, P, None)]
    bm = bmesh.new()

    def tw(u, v, w):
        return w + (tilt(u, v) if (tilt and w > 0) else 0.0)
    rings = [[bm.verts.new(B(p.x - nr[i].x * off, p.y - nr[i].y * off, tw(p.x, p.y, w))) for i, p in enumerate(outline)]
             for off, w, _ in prof]
    for b in range(len(prof) - 1):
        A_, C_ = rings[b], rings[b + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A_[i], A_[j], C_[j], C_[i])).material_index = ZONE[prof[b][2]]
    bm.faces.new(rings[-1]).material_index = ZONE["pad"]                     # flat plate top (n-gon)
    bc = bm.verts.new(B(0, 0, back))
    for i in range(n):
        bm.faces.new((rings[0][(i + 1) % n], rings[0][i], bc)).material_index = ZONE["rim"]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def add_dots(bm, spots, r=0.016, ns=5):
    """big low bolt dots: 5-sided prisms standing 5 mm proud of the plate"""
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    for (u, v) in spots:
        loc, nrm = tree.ray_cast(B(u, v, 0.4), B(0, 0, -1))[:2]
        if loc is None:
            continue
        M_ = Matrix.Translation(loc) @ Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()
        ring = lambda h: [bm.verts.new(M_ @ Vector((r * math.cos(a), r * math.sin(a), h)))
                          for a in (math.pi / 2 + 2 * math.pi * k / ns for k in range(ns))]
        lo, hi = ring(-0.004), ring(0.005)
        fs = [bm.faces.new(lo[::-1]), bm.faces.new(hi)]
        for k in range(ns):
            j = (k + 1) % ns
            fs.append(bm.faces.new((lo[k], lo[j], hi[j], hi[k])))
        for f in fs:
            f.material_index = ZONE["bolt"]


# ------------------------------------------------------------------ objects, colours, material
MAT = bpy.data.materials.new("M_Climb2_Hold")
_nt = MAT.node_tree
_bs = next(n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED")
_ca = _nt.nodes.new("ShaderNodeVertexColor"); _ca.layer_name = "Col"
_nt.links.new(_ca.outputs["Color"], _bs.inputs["Base Color"])
_bs.inputs["Roughness"].default_value = 0.9
_bs.inputs["Metallic"].default_value = 0.0
MAT.diffuse_color = (*COL["rim"], 1)
MAT["lowpoly"] = True

ROOTC = bpy.data.collections.new("Climb2Holds"); bpy.context.scene.collection.children.link(ROOTC)


def to_object(name, bm, cname):
    c = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
    if c.name not in ROOTC.children:
        ROOTC.children.link(c)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    for f in bm.faces:
        f.smooth = False                                     # flat-shaded: one normal per face
    bm.normal_update()
    uvl = bm.loops.layers.uv.verify()                       # box projection by face normal
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        for l in f.loops:
            co = l.vert.co
            uv = (co.y, co.z) if ax == 0 else ((co.x, co.z) if ax == 1 else (co.x, co.y))
            l[uvl].uv = (uv[0] * 2 + 0.5, uv[1] * 2 + 0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    inv = {v: k for k, v in ZONE.items()}
    for p in me.polygons:
        col = (*COL[inv[p.material_index]], 1.0)
        for li in p.loop_indices:
            attr.data[li].color = col
        p.material_index = 0
    me.materials.append(MAT)
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    return o


def border(outline):
    return min(0.040, 0.46 * min_halfwidth(outline))


def grip(name, outline, R, cname):
    vt = max(p.y for p in outline)
    e = bpy.data.objects.new("Grip_" + name, None)
    e.empty_display_size = 0.03
    e.location = B(0, vt - 0.6 * border(outline), R * 0.95)
    bpy.data.collections[cname].objects.link(e)


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ------------------------------------------------------------------ the six holds
SPEC = {
    # name: (outline, (border top R, plate top P), dot spots as fractions of the half-size, tilt)
    "Jug": (ol_ellipse(0.118, 0.105, 10), (0.050, 0.064), [(-0.42, 0.05), (0.42, 0.05)], None),
    "Edge": (ol_stadium(0.140, 0.046, 10), (0.036, 0.046), [(-0.62, 0.0), (0.62, 0.0)], None),
    "Sloper": (ol_bean(0.128, 0.078, 10), (0.044, 0.056), [(-0.26, 0.0), (0.48, 0.18)],
               lambda u, v: 0.016 * (u / 0.128)),
    "Pinch": (ol_peanut(0.100, 0.066, 0.30, 12, True), (0.044, 0.056), [(0.0, 0.46), (0.0, -0.46)], None),
    "Bar": (ol_peanut(0.160, 0.062, 0.30, 12, False), (0.042, 0.054), [(-0.62, 0.0), (0.62, 0.0)], None),
    "Crimp": (ol_rtri(0.125, 0.040, 9), (0.040, 0.052), [(-0.38, -0.26), (0.38, -0.26)], None),
}
report = {}
for name, (ol, (R, P), dots, tilt) in SPEC.items():
    ol = centred(ol)
    bm = lp_hold(ol, R, P, border(ol), tilt=tilt)
    hu = max(abs(p.x) for p in ol); hv = max(abs(p.y) for p in ol)
    add_dots(bm, [(fx * hu, fy * hv) for fx, fy in dots])
    o = to_object("SM_Hold_" + name, bm, name)
    grip(name, ol, R, name)
    report[o.name] = tris(o)

# ------------------------------------------------------------------ answer pill + yellow ring
ANS_OL = centred(ol_stadium(0.220, 0.100, 20))             # wide pill, 0.44 x 0.20 m (same as the toon version)
ANS_R, ANS_P, ANS_T = 0.050, 0.063, 0.036                  # plate top 0.063: Word_Answer stays at (0, 0, 0.065)
ANS_DOTS = [(-0.78, 0.0), (0.78, 0.0)]


def answer_bm(ol, back=-0.12, dots=True):
    bm = lp_hold(ol, ANS_R, ANS_P, ANS_T, back=back)
    if dots:
        hu = max(abs(p.x) for p in ol); hv = max(abs(p.y) for p in ol)
        add_dots(bm, [(fx * hu, fy * hv) for fx, fy in ANS_DOTS])
    return bm


o = to_object("SM_Hold_Answer", answer_bm(ANS_OL), "Answer")
report[o.name] = tris(o)
e = bpy.data.objects.new("Grip_Answer", None); e.empty_display_size = 0.03
e.location = B(0, max(p.y for p in ANS_OL) - 0.6 * ANS_T, ANS_R * 0.95); bpy.data.collections["Answer"].objects.link(e)
wa = bpy.data.objects.new("Word_Answer", None); wa.empty_display_size = 0.05
wa.location = B(0, 0, ANS_P + 0.002); bpy.data.collections["Answer"].objects.link(wa)

nr = normals2(ANS_OL)
RING = [(-0.004, -0.006), (0.026, -0.006), (0.024, 0.016), (0.0, 0.020)]   # (outward offset, w): a chunky closed band
bm = bmesh.new()
rings = [[bm.verts.new(B(p.x + nr[i].x * a, p.y + nr[i].y * a, w)) for i, p in enumerate(ANS_OL)] for a, w in RING]
for k in range(len(RING)):
    A_, C_ = rings[k], rings[(k + 1) % len(RING)]
    for i in range(len(ANS_OL)):
        j = (i + 1) % len(ANS_OL)
        bm.faces.new((A_[i], A_[j], C_[j], C_[i])).material_index = ZONE["glow"]
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
o = to_object("SM_Hold_AnswerRing", bm, "Answer")
report[o.name] = tris(o)


# ------------------------------------------------------------------ break pieces: the pill in seven chunks
def cut(bm, co, no):
    """keep the side of the plane (co, no) that no points AWAY from; fill the cut with core-coloured faces"""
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
    bm = answer_bm(src_ol, back=-0.03, dots=False)
    c3 = B(cx, cy, 0)
    for a, sgn in ((a0, 1), (a1, -1)):
        d = Vector((math.cos(a), math.sin(a)))
        nrm2 = Vector((d.y, -d.x)) * sgn
        cut(bm, c3, B(nrm2.x, nrm2.y, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    hu = max(abs(p.x) for p in src_ol); hv = max(abs(p.y) for p in src_ol)
    mine = []
    for fx, fy in ANS_DOTS:
        a = math.atan2(fy * hv - cy, fx * hu - cx) % (2 * math.pi)
        if a0 <= a < a1 or a0 <= a + 2 * math.pi < a1:
            mine.append((fx * hu, fy * hv))
    add_dots(bm, mine, ns=4)
    o = to_object("SM_HoldBreak_%d" % k, bm, "Break")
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
