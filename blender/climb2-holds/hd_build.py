"""Jungle Climb holds (B1, 18 Dec 2026): sports/snow/models/climb/climb2-holds.glb. Run headless:
  blender -b --factory-startup -P hd_build.py -- --out <climb2-holds.glb> [--blend <climb2-holds.blend>] [--grey]

Look (cartoon with outline since 18 Dec; shapes after ref2, our own design): a flat white pad sitting in a thick royal
blue rim (#1f4fd8), two simple dark dots for the bolts. Holds are fully smooth and closed (the game draws an inverted-hull
outline); break pieces keep crisp cut edges. Colours are vertex colours (COLOR_0, linear) on ONE material, M_Climb2_Hold.

Axes = B3's climb-holds.glb (glTF): x across the wall, y up the wall, z out of the wall; the wall face is z 0 and every
hold reaches 0.12 m behind it (relief tolerance). All meshes and Grip_* empties sit at the scene root, origin 0, like B3's.
In Blender that is (u across, v up, w out) -> (x = u, y = -w, z = v).

Nodes: SM_Hold_Jug, _Edge, _Sloper, _Pinch, _Bar, _Crimp (<= 300 tris, 24 rim points, flat plates), SM_Hold_Answer (a wide pill
0.44 x 0.20 m as in toon1, flat plate for the word, <= 600 tris, SM_Hold_AnswerRing = its yellow foot ring as its own mesh, Word_Answer empty at the pad centre), SM_HoldBreak_0..6 (the answer hold cut into seven pieces
that fit back together in the answer hold's own frame; cut faces show the ceramic's inside, the back is cut off just
behind the wall face so they tumble as chunks), Grip_<name> empties for the fingers (top front of each hold).
--grey: the same shapes in one grey (the greybox commit).
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT, BLEND, GREY = arg("--out"), arg("--blend"), "--grey" in argv

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

def lin(h):
    """#rrggbb (sRGB) -> linear"""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# cartoon look (cel + outline, 18 Dec): flat colours, linear vertex colours, no pure black or white.
# Shadow tones for the game's cel step: rim #13308a, pad about #b9bccb.
COL = {"pad": lin("#f3f2ee"), "rim": lin("#1f4fd8"), "bolt": lin("#232a3c"), "core": lin("#d6d0c2"), "glow": lin("#ffd23a")}
if GREY:
    COL = {k: (0.5, 0.5, 0.5) for k in COL}
ZONE = {"rim": 0, "pad": 1, "bolt": 2, "core": 3, "glow": 4}


def B(u, v, w):
    """hold frame (u across, v up, w out of the wall) -> Blender"""
    return Vector((u, -w, v))


# ------------------------------------------------------------------ outlines (2D, CCW, evenly spaced, centred)
def resample_closed(pts, n):
    pts = [Vector(p) for p in pts]
    seg = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    L = [ (b - a).length for a, b in seg]
    tot = sum(L)
    out, k, acc = [], 0, 0.0
    for i in range(n):
        s = tot * i / n
        while acc + L[k] < s:
            acc += L[k]; k += 1
        t = (s - acc) / max(L[k], 1e-12)
        out.append(seg[k][0].lerp(seg[k][1], t))
    return out


def dense(f, m=720):
    return [f(2 * math.pi * i / m) for i in range(m)]


def sgnpow(t, p):
    return math.copysign(abs(t) ** p, t)


def ol_ellipse(a, b, n):
    return resample_closed(dense(lambda t: (a * math.cos(t), b * math.sin(t))), n)


def ol_stadium(a, b, n):
    """capsule, half-length a (with the round ends), half-height b"""
    return resample_closed(dense(lambda t: (a * sgnpow(math.cos(t), 0.28), b * math.sin(t))), n)


def ol_super(a, b, e, n):
    """superellipse |x/a|^e + |y/b|^e = 1 (e 2 = ellipse, higher = squarer)"""
    return resample_closed(dense(lambda t: (a * sgnpow(math.cos(t), 2 / e), b * sgnpow(math.sin(t), 2 / e))), n)


def ol_bean(a, b, n):
    """kidney / teardrop: a big lobe at +u, narrower at -u, a soft dent in the top edge"""
    def f(t):
        x, y = a * math.cos(t), b * math.sin(t) * (1 + 0.38 * math.cos(t))
        y -= 0.22 * b * math.exp(-((t - math.pi * 0.5) / 0.55) ** 2) * (1 if math.sin(t) > 0 else 0)
        return (x, y)
    return resample_closed(dense(f), n)


def ol_peanut(a, b, waist, n, vertical):
    """dumbbell: lobes at the ends of the long axis, a waist in the middle"""
    def f(t):
        x, y = a * sgnpow(math.cos(t), 0.75), b * sgnpow(math.sin(t), 0.75)
        y *= 1 - waist * math.exp(-(x / (0.42 * a)) ** 2)
        return (y, x) if vertical else (x, y)
    return resample_closed(dense(f), n)


def ol_rtri(R, rc, n):
    """rounded triangle pointing up, circumradius R, corner radius rc"""
    cs = [Vector((R * math.cos(a), R * math.sin(a))) for a in (math.pi / 2, math.pi / 2 + 2 * math.pi / 3, math.pi / 2 + 4 * math.pi / 3)]
    pts = []
    for i, c in enumerate(cs):
        cc = c * ((R - 2 * rc) / R)                     # corner circle centre: its circle touches both edges
        a_mid = math.atan2(c.y, c.x)
        for k in range(40):
            a = a_mid - math.pi / 3 + (2 * math.pi / 3) * k / 39
            pts.append((cc.x + rc * math.cos(a), cc.y + rc * math.sin(a)))
    return resample_closed(pts, n)


def centred(pts):
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    c = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2))
    pts = [p - c for p in pts]
    area = sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]                  # always counter-clockwise (normals2 needs it)


def normals2(pts):
    n = len(pts)
    out = []
    for i in range(n):
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        out.append(Vector((t.y, -t.x)))           # CCW outline: right-hand normal points out
    return out


def min_halfwidth(pts):
    """smallest distance from the centre to the outline (rim thickness guard)"""
    return min(p.length for p in pts)


# ------------------------------------------------------------------ one hold
RIM4 = [(0.0, 0.0), (0.10, 0.62), (0.50, 1.0), (1.05, 0.76)]                       # a fat round roll
RIM6 = [(0.0, 0.0), (0.05, 0.42), (0.20, 0.84), (0.50, 1.0), (0.82, 0.92), (1.05, 0.76)]   # rounder (answer hold)


def hold_bm(outline, H, t=None, pad_rings=None, back=-0.12, tilt=None, rim=RIM4):
    """outline: 2D CCW points (outer rim at the wall face). H = (rim top w, pad top w).
    Returns bmesh (Blender coords) with face material_index = zone, plus the pad's 3D centre."""
    n = len(outline)
    nr = normals2(outline)
    t = t or min(0.044, 0.50 * min_halfwidth(outline))
    rim_w, pad_w = H
    # rim profile: (inward offset, w)
    prof = [(a * t, b * rim_w) for a, b in rim]
    bm = bmesh.new()
    rings = []
    def tw(u, v, w):
        return w + (tilt(u, v) if (tilt and w > 0) else 0.0)
    for off, w in prof:
        rings.append([bm.verts.new(B(p.x - nr[i].x * off, p.y - nr[i].y * off, tw(p.x, p.y, w)))
                      for i, p in enumerate(outline)])
    groove = [Vector((p.x - nr[i].x * 1.05 * t, p.y - nr[i].y * 1.05 * t)) for i, p in enumerate(outline)]
    pr = pad_rings or [(0.88, pad_w - 0.0015)]                # a flat plate sitting just below the rim top (toon1)
    for s, w in pr:
        rings.append([bm.verts.new(B(g.x * s, g.y * s, tw(g.x * s, g.y * s, w))) for g in groove])
    zone_of_band = ["rim"] * (len(prof) - 1) + ["pad"] * len(pr)
    for b, (A, C) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((A[i], A[j], C[j], C[i]))
            f.material_index = ZONE[zone_of_band[b]]
    top = bm.verts.new(B(0, 0, tw(0, 0, pad_w)))
    for i in range(n):
        f = bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], top))
        f.material_index = ZONE["pad"]
    bc = bm.verts.new(B(0, 0, back))
    for i in range(n):
        f = bm.faces.new((rings[0][(i + 1) % n], rings[0][i], bc))
        f.material_index = ZONE["rim"]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm, t


NB = 6


def add_bolts(bm, spots, stud=False):
    """bolt heads as simple dark dots: low 6-sided domes sunk into the pad at 2D spots (found by casting down onto the pad)"""
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    for (u, v) in spots:
        hit = tree.ray_cast(B(u, v, 0.4), B(0, 0, -1))
        loc, nrm = hit[0], hit[1]
        if loc is None:
            continue
        M_ = Matrix.Translation(loc) @ Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()
        r, h0, h1, h2 = 0.012, -0.004, 0.0022, 0.0036
        if stud:                                           # break pieces: a 6-tri stud (square pyramid) reads the same
            q = [bm.verts.new(M_ @ Vector((r * math.cos(a), r * math.sin(a), h0))) for a in (math.pi / 4 + math.pi / 2 * k for k in range(4))]
            ap = bm.verts.new(M_ @ Vector((0, 0, h2)))
            fs = [bm.faces.new((q[k], q[(k + 1) % 4], ap)) for k in range(4)] + [bm.faces.new(q[::-1])]
            for f in fs:
                f.material_index = ZONE["bolt"]
            continue
        lo = [bm.verts.new(M_ @ Vector((r * math.cos(a), r * math.sin(a), h0))) for a in (2 * math.pi * k / NB for k in range(NB))]
        hi = [bm.verts.new(M_ @ Vector((r * math.cos(a), r * math.sin(a), h1))) for a in (2 * math.pi * k / NB for k in range(NB))]
        tp = bm.verts.new(M_ @ Vector((0, 0, h2)))
        fs = [bm.faces.new(lo[::-1])]                       # flat bottom (an n-gon, triangulated later)
        for k in range(NB):
            j = (k + 1) % NB
            fs += [bm.faces.new((lo[k], lo[j], hi[j], hi[k])), bm.faces.new((hi[k], hi[j], tp))]
        for f in fs:
            f.material_index = ZONE["bolt"]


# ------------------------------------------------------------------ objects, colours, material
MAT = bpy.data.materials.new("M_Climb2_Hold")
_nt = MAT.node_tree
_bs = next(n for n in _nt.nodes if n.type == "BSDF_PRINCIPLED")
_ca = _nt.nodes.new("ShaderNodeVertexColor"); _ca.layer_name = "Col"
_nt.links.new(_ca.outputs["Color"], _bs.inputs["Base Color"])
_bs.inputs["Roughness"].default_value = 0.6
_bs.inputs["Metallic"].default_value = 0.0
MAT.diffuse_color = (*COL["pad"], 1)

ROOTC = bpy.data.collections.new("Climb2Holds"); bpy.context.scene.collection.children.link(ROOTC)


def to_object(name, bm, cname, hard=None):
    c = bpy.data.collections.get(cname) or bpy.data.collections.new(cname)
    if c.name not in ROOTC.children:
        ROOTC.children.link(c)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    if hard:                                                # break pieces only: crisp edges at the cuts
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(hard):
                e.smooth = False
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], ngon_method="BEAUTY")
    bm.normal_update()
    uvl = bm.loops.layers.uv.verify()                       # box projection by face normal (cut faces are side-on)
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
    for p in me.polygons:
        p.material_index = 0
    me.materials.append(MAT)
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    return o


def grip(name, outline, H, cname, inset=0.35):
    vt = max(p.y for p in outline)
    t = min(0.044, 0.50 * min_halfwidth(outline))
    e = bpy.data.objects.new("Grip_" + name, None)
    e.empty_display_size = 0.03
    e.location = B(0, vt - inset * t * 2, H[0] * 0.95)
    bpy.data.collections[cname].objects.link(e)
    return e


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ------------------------------------------------------------------ the six holds + the answer hold
SPEC = {
    # name: (outline, (rim top, pad top), bolt spots as fractions of the half-size, tilt)
    "Jug": (ol_ellipse(0.118, 0.105, 24), (0.062, 0.059), [(-0.46, 0.05), (0.46, 0.05)], None),
    "Edge": (ol_stadium(0.140, 0.046, 24), (0.042, 0.040), [(-0.70, 0.0), (0.70, 0.0)], None),
    "Sloper": (ol_bean(0.128, 0.078, 24), (0.054, 0.051), [(-0.28, 0.0), (0.50, 0.20)],
               lambda u, v: 0.016 * (u / 0.128)),
    "Pinch": (ol_peanut(0.100, 0.066, 0.30, 24, True), (0.054, 0.051), [(0.0, 0.48), (0.0, -0.48)], None),
    "Bar": (ol_peanut(0.160, 0.062, 0.30, 24, False), (0.050, 0.047), [(-0.70, 0.0), (0.70, 0.0)], None),
    "Crimp": (ol_rtri(0.125, 0.040, 24), (0.048, 0.045), [(-0.32, -0.22), (0.32, -0.22)], None),
}
report = {}
for name, (ol, H, bolts, tilt) in SPEC.items():
    ol = centred(ol)
    bm, t = hold_bm(ol, H, tilt=tilt)
    hu = max(abs(p.x) for p in ol); hv = max(abs(p.y) for p in ol)
    add_bolts(bm, [(fx * hu, fy * hv) for fx, fy in bolts])
    o = to_object("SM_Hold_" + name, bm, name)
    grip(name, ol, H, name)
    report[o.name] = tris(o)

# answer hold: a big round-ish jug (0.40 x 0.30 m) with a flat pad for the word
ANS_OL = centred(ol_stadium(0.220, 0.100, 32))             # wide pill, 0.44 x 0.20 m
ANS_H = (0.066, 0.063)
ANS_PAD = [(0.92, 0.0615), (0.55, 0.063)]
ANS_BOLTS = [(-0.74, 0.0), (0.74, 0.0)]


def answer_bm(ol, back=-0.12, pad=None, bolts=True, rim=RIM6):
    bm, t = hold_bm(ol, ANS_H, pad_rings=pad or ANS_PAD, t=0.040, back=back, rim=rim)
    if bolts:
        hu = max(abs(p.x) for p in ol); hv = max(abs(p.y) for p in ol)
        add_bolts(bm, [(fx * hu, fy * hv) for fx, fy in ANS_BOLTS])
    return bm


o = to_object("SM_Hold_Answer", answer_bm(ANS_OL), "Answer")
grip("Answer", ANS_OL, ANS_H, "Answer", inset=0.25)
wa = bpy.data.objects.new("Word_Answer", None); wa.empty_display_size = 0.05
wa.location = B(0, 0, ANS_H[1] + 0.002); bpy.data.collections["Answer"].objects.link(wa)
report[o.name] = tris(o)

# SM_Hold_AnswerRing: the yellow ring round the answer hold's foot (toon1); a separate closed tube so the game can pulse it
nr = normals2(ANS_OL)
RING = [(-0.006, -0.008), (0.020, -0.006), (0.017, 0.011), (-0.004, 0.013)]   # (outward offset, w), a closed loop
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


# ------------------------------------------------------------------ break pieces: the answer hold in seven chunks
def cut(bm, co, no):
    """keep the side of the plane (co, no) that no points AWAY from; fill the cut with core-coloured faces"""
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if edges:
        before = set(bm.faces)
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        new = [f for f in bm.faces if f not in before]
        bmesh.ops.triangulate(bm, faces=new)
        for f in bm.faces:
            if f not in before:
                f.material_index = ZONE["core"]


PIECES = []
src_ol = centred(ol_stadium(0.220, 0.100, 10))
cx, cy = 0.035, -0.02                                     # crack centre a little off the middle
angs = [0.35, 1.45, 2.45, 2.95, 3.55, 4.55, 5.55]          # 7 wedges, a little uneven (the bolt ones narrow)
for k in range(len(angs)):
    a0, a1 = angs[k], angs[(k + 1) % len(angs)] + (2 * math.pi if k == len(angs) - 1 else 0)
    bm = answer_bm(src_ol, back=-0.03, pad=[(0.6, 0.063)], bolts=False, rim=RIM4)   # shallow back: chunks, not columns
    c3 = B(cx, cy, 0)
    # wedge between the rays at a0 and a1 (each < 180 deg): keep the inner side of both planes
    for a, sgn in ((a0, 1), (a1, -1)):
        d = Vector((math.cos(a), math.sin(a)))
        nrm2 = Vector((d.y, -d.x)) * sgn                   # points out of the wedge
        cut(bm, c3, B(nrm2.x, nrm2.y, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    hu = max(abs(p.x) for p in src_ol); hv = max(abs(p.y) for p in src_ol)
    mine = []                                              # whole bolts go to the piece their centre is in
    for fx, fy in ANS_BOLTS:
        a = math.atan2(fy * hv - cy, fx * hu - cx) % (2 * math.pi)
        if a0 <= a < a1 or a0 <= a + 2 * math.pi < a1:
            mine.append((fx * hu, fy * hv))
    add_bolts(bm, mine, stud=True)
    o = to_object("SM_HoldBreak_%d" % k, bm, "Break", hard=60)
    report[o.name] = tris(o)
    PIECES.append(o)

bpy.context.view_layer.update()
dims = {o.name: [round(x, 3) for x in (o.dimensions.x, o.dimensions.z, o.dimensions.y)] for o in bpy.data.objects if o.type == "MESH"}
if OUT:
    for o in bpy.data.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_animations=False, export_extras=False, export_cameras=False, export_lights=False,
                              export_vertex_color="ACTIVE")
    report["_glb_bytes"] = os.path.getsize(OUT)
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
report["_dims_uvw"] = dims
print("@@JSON@@" + json.dumps(report))
