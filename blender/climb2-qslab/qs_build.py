"""Jungle Climb v176 QUESTION SLAB (B1, 20 Dec 2026): a big stone slab on the wall above the three answer holds; the game
draws the question text on its own plane just in front of the slab's flat face (no text in the model). Run headless:
  blender -b --factory-startup -P qs_build.py -- --outdir <dir> [--blend <file.blend>]
writes <dir>/climb2-qslab.glb (about 2.6 x 0.9 x 0.22 m) and <dir>/climb2-qslab-s.glb (about 1.9 m wide).

Frame (glTF): x across, +y up, +z out of the wall; the back face is flat at z 0 (rock contact), origin at its centre.
Each file: one mesh SM_QSlab + an empty Text_QSlab at the centre of the flat face (extras face_w / face_h in m, the
face's flat rectangle), so the text plane goes at Text_QSlab + a few mm.
Shape: a slightly irregular rock outline lofted through a chunky bevelled rim into a clean flat face (2.3 x 0.64 m,
1.6 x 0.64 on the small one) 4 cm below the rim top. Look matches the v175/v176 canyon holds: one light grey (#c9cdd1)
vertex colour, smooth shading with crisp profile edges and a crisp flat face, M_Climb2_QSlab extras {"canyon": true}
(climb.js draws canyon kits lit and smooth). <= 400 tris each.
"""
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUTDIR, BLEND = arg("--outdir"), arg("--blend")

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


STONE = lin("#c9cdd1")


def B(x, y, z):
    """glTF (x across, y up, z out) -> Blender (x, -z, y)"""
    return Vector((x, -z, y))


def sgnpow(t, p):
    return math.copysign(abs(t) ** p, t)


def superellipse(a, b, e, n, phase=0.0):
    return [Vector((a * sgnpow(math.cos(t), 2 / e), b * sgnpow(math.sin(t), 2 / e)))
            for t in (phase + 2 * math.pi * i / n for i in range(n))]


MAT = bpy.data.materials.new("M_Climb2_QSlab")
_nt = MAT.node_tree
_bs = next(n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED")
_ca = _nt.nodes.new("ShaderNodeVertexColor"); _ca.layer_name = "Col"
_nt.links.new(_ca.outputs["Color"], _bs.inputs["Base Color"])
_bs.inputs["Roughness"].default_value = 0.9
_bs.inputs["Metallic"].default_value = 0.0
MAT.diffuse_color = (*STONE, 1)
MAT["canyon"] = True


def slab(name, W, H, D, FW, FH, n, seed):
    """W x H outer, D deep; flat face FW x FH at depth D - 0.03. Rings share the same parameter t, so the rim lofts
    from the rough outline into the clean face rectangle."""
    rnd = random.Random(seed)
    # a chiselled rock outline: ~11 key directions with their own radius, straight-ish facets between them (linear in
    # angle), on a squarish superellipse; the same sample angles as the face ring, so the rim lofts without a twist
    K = 9
    keys = sorted((2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / K, 1.0 + rnd.uniform(-0.075, 0.05)) for k in range(K))
    def kr(t):
        t %= 2 * math.pi
        for k in range(K):
            a0, r0 = keys[k - 1]; a1, r1 = keys[k]
            a0 -= 2 * math.pi if k == 0 else 0
            if a0 <= t <= a1 or (k == 0 and t >= keys[-1][0] and (t - 2 * math.pi) <= a1):
                tt = t - 2 * math.pi if t > a1 + 1e-9 and k == 0 else t
                return r0 + (r1 - r0) * (tt - a0) / (a1 - a0)
        return 1.0
    base = superellipse(W / 2, H / 2, 3.6, n, phase=0.11)
    outer = []
    for i, p in enumerate(base):
        t = 0.11 + 2 * math.pi * i / n
        r = kr(t)
        outer.append(Vector((p.x * (1 + (r - 1) * 0.55), p.y * (1 + (r - 1) * 2.2))))   # lumps mostly up/down: keep the width
    face = superellipse(FW / 2, FH / 2, 7.0, n, phase=0.11)           # a clean rounded rectangle for the text
    fz = D - 0.04
    # rings: (lerp outer -> face, z, z jitter)
    prof = [(-0.025, 0.0, 0.0), (0.0, D * 0.62, 0.016), (0.24, D - 0.006, 0.010), (0.66, D, 0.005), (1.0, fz, 0.0)]
    bm = bmesh.new()
    rings = []
    for s, z, zj in prof:
        rr = []
        for i in range(n):
            p = outer[i].lerp(face[i], s) if s >= 0 else outer[i] * (1 - s * 0.6)   # (s < 0: the foot flares a little)
            rr.append(bm.verts.new(B(p.x, p.y, z + rnd.uniform(-zj, zj))))
        rings.append(rr)
    for b in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[b][i], rings[b][j], rings[b + 1][j], rings[b + 1][i]))
    fc = bm.faces.new(rings[-1]); fc.material_index = 1               # the flat face (n-gon)
    bk = bm.faces.new(rings[0][::-1]); bk.material_index = 2          # the flat back on the rock
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:                                                # crisp: the profile's corners, the face rim, the back rim
        if len(e.link_faces) != 2:
            continue
        f1, f2 = e.link_faces
        if f1.material_index != f2.material_index or e.calc_face_angle(0) > math.radians(38):
            e.smooth = False
    bm.normal_update()
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        ax = max(range(3), key=lambda k: abs(f.normal[k]))
        for l in f.loops:
            co = l.vert.co
            uv = (co.y, co.z) if ax == 0 else ((co.x, co.z) if ax == 1 else (co.x, co.y))
            l[uvl].uv = (uv[0] * 0.5 + 0.5, uv[1] * 0.5 + 0.5)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    for li in range(len(me.loops)):
        attr.data[li].color = (*STONE, 1.0)
    for p in me.polygons:
        p.material_index = 0
    me.materials.append(MAT)
    o = bpy.data.objects.new("SM_QSlab", me)
    t = bpy.data.objects.new("Text_QSlab", None); t.empty_display_size = 0.1
    t.location = B(0, 0, fz); t["face_w"] = round(FW, 3); t["face_h"] = round(FH, 3)
    return o, t


report = {}
VARIANTS = [("climb2-qslab", dict(W=2.60, H=0.90, D=0.22, FW=2.30, FH=0.64, n=30, seed=4)),
            ("climb2-qslab-s", dict(W=1.90, H=0.90, D=0.22, FW=1.60, FH=0.64, n=26, seed=9))]
for fname, kw in VARIANTS:
    c = bpy.data.collections.new(fname); bpy.context.scene.collection.children.link(c)
    o, t = slab(fname, **kw)
    c.objects.link(o); c.objects.link(t)
    o.name = "SM_QSlab"; t.name = "Text_QSlab"                         # same names in both files (one per file)
    report[fname] = {"tris": sum(len(p.vertices) - 2 for p in o.data.polygons), "obj": o.name, "text": t.name}
    bpy.context.view_layer.update()
    report[fname]["size_xyz"] = [round(o.dimensions.x, 3), round(o.dimensions.z, 3), round(o.dimensions.y, 3)]
    if OUTDIR:
        for x in bpy.data.objects:
            x.select_set(False)
        o.select_set(True); t.select_set(True)
        path = os.path.join(OUTDIR, fname + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                                  export_animations=False, export_extras=True, export_cameras=False, export_lights=False,
                                  export_vertex_color="ACTIVE")
        report[fname]["bytes"] = os.path.getsize(path)
    # rename so the second variant can reuse the names in its own file; the .blend keeps both, suffixed
    o.name = "SM_QSlab__" + fname; t.name = "Text_QSlab__" + fname
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("@@JSON@@" + json.dumps(report))
