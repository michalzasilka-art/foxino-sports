"""FoxSports DARTS kit (B1 / lane A, 20 Dec 2026): five GLBs for sports/snow/models/darts/, in the lit low-poly look of
the shipped FoxSports kits (vertex colours, lit, no outline, no text). Run headless:
  blender -b --factory-startup -P dt_build.py -- --outdir <dir> [--blend <file.blend>]

Frame (glTF): x across, +y up, +z toward the player. Blender B(x, y, z) = (x, -z, y).
  darts-board.glb   SM_Board: a round soft-tip board 1.0 m across, back flat at z 0, flat face at z 0.06, origin at the
                    centre. Bright rings and wedges, a chunky orange rim. Empty Board_Face at the face centre.
  darts-target.glb  answer target 0.32 m across, back at z 0 (put it on the board face): SM_Target (bull = the word disc,
                    inner, outer rings) + SM_TargetRim (neutral, own material M_Darts_TargetRim: the game tints it).
                    Empty Text_Target at the word disc centre, extras face_r.
  darts-dart.glb    a soft-tip dart 0.16 m: rounded rubber tip at the origin pointing -z; nodes Tip, Barrel, Flight
                    (Barrel and Flight have their own materials and near-white vertex colours: the material colour is
                    the player's colour, set by the game).
  darts-sign.glb    a painted wooden sign 1.6 x 0.5 m for the question sentence, back at z 0, origin at its centre; a
                    cream flat face 1.44 x 0.36 m. Empty Text_Sign at the face centre, extras face_w, face_h.
  darts-stand.glb   the stand: two wooden posts, a green backer the board hangs on, a crossbar the sign hangs on, feet,
                    and a throw-line mat. Origin on the ground under the board; the backer's front is the plane z 0.
                    Empties Board_Anchor (0, 1.73, 0), Sign_Anchor (0, 2.58, 0), Throw_Line (0, 0, 2.37).
Every material: roughness 0.85, metallic 0, extras {"darts": true}; tintable ones also {"tint": true}.
"""
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUTDIR, BLEND = arg("--outdir"), arg("--blend")
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def B(x, y, z):
    return Vector((x, -z, y))


PAL = {k: lin(v) for k, v in {
    "fieldA": "#ffe08a", "fieldB": "#8fd3f4", "coral": "#f2665a", "green": "#45c37a", "band": "#2f4f8f",
    "rim": "#f29a35", "rimtop": "#ffbe5c", "back": "#6b5240",
    "bull": "#fbf3dc", "inner": "#e9579a", "outer": "#7b5cd6", "tback": "#6b5a7e", "trim": "#e6e8ea",
    "tip": "#f4e8cc", "neutral": "#f2f2f2", "neutral2": "#d9d9d9",
    "wood": "#c98b52", "woodtop": "#dda46c", "wooddk": "#9c6a3c", "paint": "#f6eedb",
    "backer": "#3f8a52", "backer2": "#357545", "mat": "#e8574a", "matline": "#f6eedb", "nail": "#8a8f96"}.items()}


FACTOR = {}


def mat(name, base="#ffffff", tint=False):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], bs.inputs["Base Color"])
    FACTOR[name] = list(lin(base)) + [1.0]
    bs.inputs["Roughness"].default_value = 0.85
    bs.inputs["Metallic"].default_value = 0.0
    m["darts"] = True
    if tint:
        m["tint"] = True
    return m


class Mesh:
    """bmesh builder: faces carry a colour; finish() = triangulate, recalc normals, smooth + sharp edges > angle."""
    def __init__(self):
        self.bm = bmesh.new()
        self.col = {}
        self.lay = self.bm.faces.layers.int.new("_cid")     # the colour rides on a face layer: it survives triangulate
        self.pal = []

    def v(self, p):
        return self.bm.verts.new(p)

    def f(self, vs, c):
        fa = self.bm.faces.new(vs)
        self.setc(fa, c)
        return fa

    def setc(self, fa, c):
        if c not in self.pal:
            self.pal.append(c)
        fa[self.lay] = self.pal.index(c)

    def lathe(self, prof, n, cfn, phase=0.0, at=Vector((0, 0, 0)), caps=True):
        """prof: [(r, z)...] in glTF (r about the z axis); r == 0 ends are fans. cfn(band, seg) -> colour."""
        rings = []
        for r, z in prof:
            if r < 1e-9:
                rings.append([self.v(at + B(0, 0, z))] * n)
            else:
                rings.append([self.v(at + B(r * math.cos(phase + 2 * math.pi * i / n), r * math.sin(phase + 2 * math.pi * i / n), z))
                              for i in range(n)])
        for b in range(len(prof) - 1):
            for i in range(n):
                j = (i + 1) % n
                q = [rings[b][i], rings[b][j], rings[b + 1][j], rings[b + 1][i]]
                uq = []
                for x in q:
                    if x not in uq:
                        uq.append(x)
                self.f(uq, cfn(b, i))
        if caps and prof[0][0] > 1e-9:
            self.f(rings[0][::-1], cfn(-1, 0))
        if caps and prof[-1][0] > 1e-9:
            self.f(rings[-1], cfn(len(prof) - 1, 0))

    def prism(self, pts, z0, z1, ctop, cside, cbot=None, m=Matrix()):
        """extrude a 2D outline (glTF x, y) from z0 to z1 (glTF z), then transform by m (glTF space)."""
        def T(x, y, z):
            p = m @ Vector((x, y, z))
            return B(p.x, p.y, p.z)
        a = [self.v(T(x, y, z0)) for x, y in pts]
        b = [self.v(T(x, y, z1)) for x, y in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self.f([a[i], a[j], b[j], b[i]], cside)
        self.f(b, ctop)
        self.f(a[::-1], cbot or cside)

    def finish(self, name, material, sharp=35):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
        layer, palette = self.lay, self.pal
        for fa in bm.faces:
            fa.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2:
                f1, f2 = e.link_faces
                if f1[layer] != f2[layer] or e.calc_face_angle(0) > math.radians(sharp):
                    e.smooth = False
        bm.normal_update()
        uvl = bm.loops.layers.uv.verify()
        for fa in bm.faces:
            ax = max(range(3), key=lambda k: abs(fa.normal[k]))
            for l in fa.loops:
                co = l.vert.co
                uv = (co.y, co.z) if ax == 0 else ((co.x, co.z) if ax == 1 else (co.x, co.y))
                l[uvl].uv = (uv[0] + 0.5, uv[1] + 0.5)
        me = bpy.data.meshes.new(name)
        cid = [fa[layer] for fa in bm.faces]
        bm.to_mesh(me); bm.free()
        attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for p in me.polygons:
            c = palette[cid[p.index]]
            for li in p.loop_indices:
                attr.data[li].color = (*c, 1.0)
        me.materials.append(material)
        return bpy.data.objects.new(name, me)


def empty(name, p, **extras):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.05; e.location = B(*p)
    for k, v in extras.items():
        e[k] = v
    return e


# ------------------------------------------------------------------ 1) board
def board():
    M = Mesh()
    N = 40
    prof = [(0, 0.0), (0.50, 0.0), (0.50, 0.070), (0.493, 0.098), (0.465, 0.112), (0.433, 0.100), (0.42, 0.064),
            (0.42, 0.060), (0.37, 0.060), (0.34, 0.060), (0.23, 0.060), (0.20, 0.060), (0.05, 0.060), (0.022, 0.060), (0, 0.060)]
    def cf(b, i):
        w = (i // 2) % 2                                   # 20 wedges, 2 segments each
        return {0: PAL["back"], 1: PAL["rim"], 2: PAL["rimtop"], 3: PAL["rimtop"], 4: PAL["rim"], 5: PAL["rim"], 6: PAL["rim"],
                7: PAL["band"], 8: (PAL["coral"] if w else PAL["green"]), 9: (PAL["fieldA"] if w else PAL["fieldB"]),
                10: (PAL["coral"] if w else PAL["green"]), 11: (PAL["fieldA"] if w else PAL["fieldB"]),
                12: PAL["green"], 13: PAL["coral"]}.get(b, PAL["back"])
    M.lathe(prof, N, cf, phase=-math.pi / 2 - math.pi / 20)   # a wedge centred straight up
    o = M.finish("SM_Board", mat("M_Darts_Board"), sharp=40)
    return [o, empty("Board_Face", (0, 0, 0.06))]


# ------------------------------------------------------------------ 2) answer target
def target():
    N = 18
    M = Mesh()
    M.lathe([(0, 0.0), (0.135, 0.0), (0.135, 0.030), (0.105, 0.030), (0.070, 0.030), (0, 0.030)], N,
            lambda b, i: {0: PAL["tback"], 1: PAL["tback"], 2: PAL["outer"], 3: PAL["inner"], 4: PAL["bull"]}.get(b, PAL["tback"]))
    t = M.finish("SM_Target", mat("M_Darts_Target"), sharp=40)
    R = Mesh()
    R.lathe([(0.128, 0.0), (0.160, 0.0), (0.158, 0.034), (0.136, 0.044), (0.128, 0.0)], N,
            lambda b, i: PAL["trim"] if b in (1, 2) else PAL["neutral2"], caps=False)
    r = R.finish("SM_TargetRim", mat("M_Darts_TargetRim", "#f5c542", tint=True), sharp=50)
    return [t, r, empty("Text_Target", (0, 0, 0.030), face_r=0.070)]


# ------------------------------------------------------------------ 3) soft-tip dart
def dart():
    N = 8
    T = Mesh()
    T.lathe([(0, 0.0), (0.0035, 0.0012), (0.0055, 0.006), (0.0052, 0.022), (0.0045, 0.038)], N, lambda b, i: PAL["tip"])
    tip = T.finish("Tip", mat("M_Darts_Tip"), sharp=60)
    Bm = Mesh()
    Bm.lathe([(0.006, 0.035), (0.0095, 0.041), (0.0095, 0.079), (0.0055, 0.087), (0.0035, 0.092), (0.0035, 0.152)], N,
             lambda b, i: PAL["neutral"] if b in (1,) else PAL["neutral2"], phase=math.pi / 8)
    barrel = Bm.finish("Barrel", mat("M_Darts_Barrel", "#3b82f6", tint=True), sharp=50)
    F = Mesh()
    fin = [(0.0015, 0.106), (0.012, 0.112), (0.029, 0.130), (0.031, 0.154), (0.022, 0.161), (0.0015, 0.161)]
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        pts = [(r, z) for r, z in fin]                  # outline in local (x = r, y = along the dart), thickness local z
        m = Matrix.Rotation(a, 4, "Z") @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        F.prism(pts, -0.0009, 0.0009, PAL["neutral"], PAL["neutral2"], PAL["neutral"], m)
    flight = F.finish("Flight", mat("M_Darts_Flight", "#ff6b4a", tint=True), sharp=30)
    return [tip, barrel, flight]


# ------------------------------------------------------------------ 4) sign
def rrect(w, h, c):
    return [(w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2),
            (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c), (-w / 2 + c, -h / 2)]


def sign():
    M = Mesh()
    W, H = 1.60, 0.50
    outs = rrect(W, H, 0.05)
    mid = rrect(W - 0.03, H - 0.03, 0.045)
    inn = rrect(W - 0.12, H - 0.10, 0.03)
    face = rrect(1.44, 0.36, 0.025)
    rings = [(outs, 0.0), (outs, 0.048), (mid, 0.068), (inn, 0.066), (face, 0.046)]
    vs = [[M.v(B(x, y, z)) for x, y in ol] for ol, z in rings]
    cols = [PAL["wood"], PAL["woodtop"], PAL["woodtop"], PAL["wooddk"]]
    n = len(outs)
    for b in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            c = cols[b]
            if b == 0 and outs[i][1] > H / 2 - 1e-6 and outs[j][1] > H / 2 - 1e-6:
                c = PAL["woodtop"]
            M.f([vs[b][i], vs[b][j], vs[b + 1][j], vs[b + 1][i]], c)
    M.f(vs[-1], PAL["paint"])
    M.f(vs[0][::-1], PAL["wooddk"])
    for sx in (-1, 1):                                  # four round nail heads on the frame corners
        for sy in (-1, 1):
            M.lathe([(0.012, 0.0), (0.011, 0.006), (0, 0.009)], 6, lambda b, i: PAL["nail"],
                    at=B(sx * (W / 2 - 0.05), sy * (H / 2 - 0.045), 0.060))
    o = M.finish("SM_Sign", mat("M_Darts_Sign"), sharp=35)
    return [o, empty("Text_Sign", (0, 0, 0.046), face_w=1.44, face_h=0.36)]


# ------------------------------------------------------------------ 5) stand
def stand():
    M = Mesh()
    def bx(c, s, top, side, bot=None, rot=None):
        before = set(M.bm.faces)
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        m = Matrix.Translation(Vector(c))
        if rot:
            m = m @ rot
        M.prism([(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)], -hz, hz, side, side, side, m)
        M.bm.normal_update()
        for fa in set(M.bm.faces) - before:
            nz = fa.normal.z
            M.setc(fa, top if nz > 0.7 else ((bot or side) if nz < -0.7 else side))
    W, PZ = 0.94, -0.09                                 # posts' centres at x +-0.94, z -0.09 (behind the backer)
    for sx in (-1, 1):
        bx((sx * W, 1.525, PZ), (0.10, 2.95, 0.10), PAL["woodtop"], PAL["wood"])           # post (stands in its foot)
        bx((sx * W, 3.12, PZ), (0.15, 0.07, 0.15), PAL["coral"], PAL["coral"])               # post cap
        bx((sx * W, 0.05, PZ), (0.26, 0.10, 0.60), PAL["woodtop"], PAL["wooddk"])          # foot
        for sz in (-1, 1):                                                                   # braces
            bx((sx * W, 0.28, PZ + sz * 0.17), (0.06, 0.46, 0.06), PAL["woodtop"], PAL["wood"],
               rot=Matrix.Rotation(sz * math.radians(-38), 4, "X"))
    # backer (an octagon panel, green), its front face at z 0
    oc = [(0.62 * math.cos(math.pi / 8 + k * math.pi / 4), 0.62 * math.sin(math.pi / 8 + k * math.pi / 4) + 1.73) for k in range(8)]
    M.prism(oc, -0.05, 0.0, PAL["backer"], PAL["backer2"], PAL["backer2"])
    bx((0, 1.73, -0.07), (1.90, 0.10, 0.05), PAL["woodtop"], PAL["wood"])                  # rail behind the backer
    bx((0, 2.58, -0.025), (1.90, 0.08, 0.05), PAL["woodtop"], PAL["wood"])                 # sign rail (front at z 0)
    bx((0, 3.04, PZ), (2.10, 0.10, 0.14), PAL["woodtop"], PAL["wood"])                     # top beam
    mat_ = rrect(1.10, 0.36, 0.06)                                                         # throw mat (x, z) on the ground
    m2 = Matrix.Translation(Vector((0, 0, 2.45))) @ Matrix.Rotation(math.radians(90), 4, "X")
    M.prism(mat_, -0.012, 0.0, PAL["mat"], PAL["mat"], PAL["mat"], m2)
    M.prism(rrect(0.96, 0.06, 0.02), -0.016, -0.011, PAL["matline"], PAL["matline"], PAL["matline"],
            Matrix.Translation(Vector((0, 0, 2.37))) @ Matrix.Rotation(math.radians(90), 4, "X"))
    o = M.finish("SM_Stand", mat("M_Darts_Stand"), sharp=35)
    return [o, empty("Board_Anchor", (0, 1.73, 0)), empty("Sign_Anchor", (0, 2.58, 0)), empty("Throw_Line", (0, 0, 2.37))]


def patch_factor(path):
    """baseColorFactor = the material's base colour (white unless tintable): three.js multiplies it with the vertex colours."""
    import struct
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for m in g.get("materials", []):
        f = FACTOR.get(m["name"])
        if f and f != [1.0, 1.0, 1.0, 1.0]:
            m.setdefault("pbrMetallicRoughness", {})["baseColorFactor"] = [round(x, 4) for x in f]
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    out = b[:8] + struct.pack("<I", 12 + 8 + len(js) + len(rest)) + struct.pack("<I", len(js)) + b"JSON" + js + rest
    open(path, "wb").write(out)


report = {}
for fname, fn in [("darts-board", board), ("darts-target", target), ("darts-dart", dart), ("darts-sign", sign), ("darts-stand", stand)]:
    objs = fn()
    c = bpy.data.collections.new(fname); bpy.context.scene.collection.children.link(c)
    for o in objs:
        c.objects.link(o)
    bpy.context.view_layer.update()
    meshes = [o for o in objs if o.type == "MESH"]
    report[fname] = {"tris": {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes}}
    if OUTDIR:
        for x in bpy.data.objects:
            x.select_set(False)
        for o in objs:
            o.select_set(True)
        path = os.path.join(OUTDIR, fname + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                                  export_animations=False, export_extras=True, export_cameras=False, export_lights=False,
                                  export_vertex_color="ACTIVE")
        patch_factor(path)
        report[fname]["bytes"] = os.path.getsize(path)
    for o in objs:                                       # keep names unique in the .blend; the GLBs carry the clean names
        o["glb_name"] = o.name
        o.name = o.name + "__" + fname.split("-")[1]
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("@@JSON@@" + json.dumps(report))
