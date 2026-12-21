"""Jungle Climb WORLD 4 (frozen ice wall) kit (B1, 20 Dec 2026). No holds in this world: the climber swings two toy ice
tools into frosted answer patches. Lit low-poly with vertex colours, no text. Run headless:
  blender -b --factory-startup -P ice_build.py -- --outdir <dir> [--blend <file.blend>]
writes into <dir>:
  climb2-icetool.glb         SM_IceTool (shaft, head, rounded blunt pick with a ball end, back knob) + SM_IceToolGrip (a fat
                             padded grip, own tintable material). Origin = the grip centre; the shaft runs +y, the pick
                             points +z. Empties Grip (0, 0, 0) and PickTip (the front of the ball end).
  climb2-iceanswer.glb       SM_IcePatch: a frosted patch 0.62 x 0.54 m, back flat on z 0, flat round face (r 0.19) at
                             z 0.05; empty Text_Patch at the face centre, extras face_r.
  climb2-iceanswer-crack.glb SM_IcePatchCrack: the same patch broken open, a jagged hole into a dark hollow; empty
                             WaterOut on the hole's lower lip (where the water pours from).
  climb2-iceslab.glb         SM_IceSlab: the question slab in ice, 2.6 x 0.9 x 0.22 m, angular clear blue-white, flat frosted
                             face 2.3 x 0.64 m at z 0.18 with empty Text_QSlab (extras face_w, face_h). Back z 0.
  climb2-crampon.glb         SM_Crampon: a toy boot plate with eight blunt rounded studs underneath; origin at the sole
                             centre (y 0 = the plate top), toe +z; empty Sole.
Materials: extras {"canyon": true} (the lit, smooth path) and {"ice": true} on the ice pieces; the tool grip also has
{"tint": true}: near-white vertex colours x baseColorFactor (default pink) = the player's colour.
"""
import bpy, bmesh, math, sys, os, json, random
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
    "shaft": "#4cc9f0", "head": "#ffcf3a", "headside": "#f2b52a", "ball": "#ff8a3d", "neutral": "#f2f2f2", "neutral2": "#dadada",
    "iceside": "#9fcfe9", "icetop": "#d4edf9", "icerim": "#bfe3f5", "frost": "#e6f3f9", "iceback": "#82b6d6", "iceunder": "#8cc0de",
    "hole": "#2c5a7c", "deep": "#1c3a56", "crackc": "#7fb2d2",
    "plate": "#3b82f6", "plateside": "#2f6bd0", "stud": "#ffd23a", "studside": "#f2b52a", "strap": "#ff5d8f"}.items()}
FACTOR = {}
AXIS_Y = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # local z -> glTF y (and local y -> glTF z)


def mat(name, base="#ffffff", tint=False, ice=False):
    if name in bpy.data.materials:                     # one shared material per name (no .001 copies)
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ca = nt.nodes.new("ShaderNodeVertexColor"); ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.35 if ice else 0.8
    bs.inputs["Metallic"].default_value = 0.0
    m["canyon"] = True
    if ice:
        m["ice"] = True
    if tint:
        m["tint"] = True
    FACTOR[name] = list(lin(base)) + [1.0]
    return m


class Mesh:
    """bmesh builder; face colours ride on an int face layer (survives triangulate / remove_doubles)."""
    def __init__(self):
        self.bm = bmesh.new()
        self.lay = self.bm.faces.layers.int.new("_cid")
        self.pal = []

    def v(self, p):
        return self.bm.verts.new(p)

    def f(self, vs, c):
        fa = self.bm.faces.new(vs)
        if c not in self.pal:
            self.pal.append(c)
        fa[self.lay] = self.pal.index(c)
        return fa

    def lathe(self, prof, n, cfn, phase=0.0, at=(0, 0, 0), m=Matrix(), caps=True):
        """prof [(r, t)...] about the local z axis; m maps local -> glTF (AXIS_Y: about glTF y); then moved to `at`."""
        at = Vector(at)
        def P(x, y, z):
            g = m @ Vector((x, y, z)) + at
            return B(g.x, g.y, g.z)
        rings = []
        for r, t in prof:
            if r < 1e-9:
                rings.append([self.v(P(0, 0, t))] * n)
            else:
                rings.append([self.v(P(r * math.cos(phase + 2 * math.pi * i / n), r * math.sin(phase + 2 * math.pi * i / n), t))
                              for i in range(n)])
        for b in range(len(prof) - 1):
            for i in range(n):
                j = (i + 1) % n
                q = []
                for x in (rings[b][i], rings[b][j], rings[b + 1][j], rings[b + 1][i]):
                    if x not in q:
                        q.append(x)
                self.f(q, cfn(b, i))
        if caps and prof[0][0] > 1e-9:
            self.f(rings[0][::-1], cfn(-1, 0))
        if caps and prof[-1][0] > 1e-9:
            self.f(rings[-1], cfn(len(prof) - 1, 0))

    def prism(self, pts, z0, z1, ctop, cside, cbot=None, m=Matrix()):
        def T(x, y, z):
            p = m @ Vector((x, y, z))
            return B(p.x, p.y, p.z)
        a = [self.v(T(x, y, z0)) for x, y in pts]
        b = [self.v(T(x, y, z1)) for x, y in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            self.f([a[i], a[j], b[j], b[i]], cside(i) if callable(cside) else cside)
        self.f(b, ctop)
        self.f(a[::-1], cbot or (cside(0) if callable(cside) else cside))

    def loft(self, rings, cfn, front_c, back_c):
        """rings [[glTF (x, y, z)...]...] of equal length, closed loops; front cap on the last ring, back cap on the first"""
        vs = [[self.v(B(*p)) for p in r] for r in rings]
        n = len(rings[0])
        for b in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                self.f([vs[b][i], vs[b][j], vs[b + 1][j], vs[b + 1][i]], cfn(b, i))
        if front_c is not None:
            self.f(vs[-1], front_c)
        if back_c is not None:
            self.f(vs[0][::-1], back_c)
        return vs

    def finish(self, name, material, sharp=35):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
        for fa in bm.faces:
            fa.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2:
                f1, f2 = e.link_faces
                if f1[self.lay] != f2[self.lay] or e.calc_face_angle(0) > math.radians(sharp):
                    e.smooth = False
        bm.normal_update()
        uvl = bm.loops.layers.uv.verify()
        for fa in bm.faces:
            ax = max(range(3), key=lambda k: abs(fa.normal[k]))
            for l in fa.loops:
                co = l.vert.co
                uv = (co.y, co.z) if ax == 0 else ((co.x, co.z) if ax == 1 else (co.x, co.y))
                l[uvl].uv = (uv[0] + 0.5, uv[1] + 0.5)
        cid = [fa[self.lay] for fa in bm.faces]
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for p in me.polygons:
            c = self.pal[cid[p.index]]
            for li in p.loop_indices:
                attr.data[li].color = (*c, 1.0)
        me.materials.append(material)
        return bpy.data.objects.new(name, me)


def empty(name, p, **extras):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.03; e.location = B(*p)
    for k, v in extras.items():
        e[k] = v
    return e


def ball(M, centre, r, c, n=8):
    s = math.sqrt(0.5)
    M.lathe([(0, -r), (r * s, -r * s), (r, 0), (r * s, r * s), (0, r)], n, lambda b, i: c, at=centre)


def sgnpow(t, p):
    return math.copysign(abs(t) ** p, t)


def superellipse(a, b, e, n, phase=0.0):
    return [Vector((a * sgnpow(math.cos(t), 2 / e), b * sgnpow(math.sin(t), 2 / e)))
            for t in (phase + 2 * math.pi * i / n for i in range(n))]


# ------------------------------------------------------------------ 1) ice tool
def icetool():
    T = Mesh()
    T.lathe([(0.015, 0.055), (0.015, 0.262), (0.020, 0.300)], 8, lambda b, i: PAL["shaft"], m=AXIS_Y)          # shaft
    head = [(-0.050, 0.300), (-0.034, 0.340), (0.030, 0.350), (0.092, 0.330), (0.142, 0.294), (0.166, 0.262),
            (0.146, 0.244), (0.110, 0.268), (0.060, 0.288), (0.020, 0.292), (-0.030, 0.282)]
    LOCAL = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))   # local (fwd, y, side) -> glTF (side, y, fwd)
    T.prism(head, -0.019, 0.019, PAL["head"], lambda i: PAL["head"] if head[i][1] > 0.3 and i < 5 else PAL["headside"], m=LOCAL)
    ball(T, (0, 0.252, 0.166), 0.024, PAL["ball"])                                                         # round blunt pick end
    ball(T, (0, 0.312, -0.052), 0.022, PAL["head"])                                                       # back knob
    tool = T.finish("SM_IceTool", mat("M_Climb2_IceTool"), sharp=40)
    G = Mesh()
    G.lathe([(0, -0.088), (0.022, -0.083), (0.031, -0.068), (0.025, -0.054), (0.026, 0.040), (0.020, 0.068)], 8,
            lambda b, i: PAL["neutral2"] if b in (1, 2) else PAL["neutral"], m=AXIS_Y, phase=math.pi / 8)
    grip = G.finish("SM_IceToolGrip", mat("M_Climb2_IceToolGrip", "#ff5d8f", tint=True), sharp=45)
    return [tool, grip, empty("Grip", (0, 0, 0)), empty("PickTip", (0, 0.252, 0.190))]


# ------------------------------------------------------------------ 2) frosted answer patch and its cracked version
PW, PH, PFR, PN = 0.31, 0.27, 0.19, 20


def patch_rings(seed):
    rnd = random.Random(seed)
    outer = [p * (1 + rnd.uniform(-0.04, 0.04)) for p in superellipse(PW, PH, 2.2, PN, phase=0.1)]
    face = superellipse(PFR, PFR, 2.0, PN, phase=0.1)
    def L(s, z, jz=0.0):
        return [(o.lerp(f, s).x, o.lerp(f, s).y, z + rnd.uniform(-jz, jz)) for o, f in zip(outer, face)]
    return outer, face, L


def icepatch():
    M = Mesh()
    outer, face, L = patch_rings(5)
    rings = [L(-0.02, 0.0), L(0.0, 0.032, 0.004), L(0.40, 0.062, 0.003), L(0.72, 0.060), L(1.0, 0.050)]
    cols = [PAL["iceside"], PAL["icetop"], PAL["icerim"], PAL["icerim"]]
    M.loft(rings, lambda b, i: cols[b], PAL["frost"], PAL["iceback"])
    o = M.finish("SM_IcePatch", mat("M_Climb2_Ice", ice=True), sharp=35)
    return [o, empty("Text_Patch", (0, 0, 0.050), face_r=PFR)]


def icepatch_crack():
    M = Mesh()
    outer, face, L = patch_rings(5)
    rnd = random.Random(17)
    rings = [L(-0.02, 0.0), L(0.0, 0.032, 0.004), L(0.40, 0.062, 0.003), L(0.72, 0.060)]
    # the broken frosted lip: a jagged ring (alternate in / out) a little inside the old face edge
    jag = []
    for i, f in enumerate(face):
        k = (rnd.uniform(0.55, 0.78) if i % 2 else rnd.uniform(0.86, 1.0)) * (1 + rnd.uniform(-0.05, 0.05))
        jag.append((f.x * k, f.y * k, 0.050 + rnd.uniform(-0.006, 0.004)))
    wall = [(x * 0.82, y * 0.82, 0.018) for x, y, z in jag]
    floor = [(x * 0.55, y * 0.55, 0.006) for x, y, z in jag]
    crack_segs = {2, 7, 13, 16}
    def cf(b, i):
        if b < 3:
            return PAL["crackc"] if (b == 1 and i in crack_segs) else [PAL["iceside"], PAL["icetop"], PAL["icerim"]][b]
        if b == 3:
            return PAL["frost"] if i % 2 == 0 else PAL["icerim"]                        # what's left of the frosted face
        if b == 4:
            return PAL["hole"]
        return PAL["deep"]
    vs = M.loft(rings + [jag, wall, floor], cf, PAL["deep"], PAL["iceback"])
    o = M.finish("SM_IcePatchCrack", mat("M_Climb2_Ice", ice=True), sharp=30)
    lo = min(jag, key=lambda p: p[1])
    return [o, empty("WaterOut", (0, lo[1] * 0.85, 0.040))]


# ------------------------------------------------------------------ 3) ice question slab
def iceslab():
    W, H, D, FW, FH, n = 2.60, 0.90, 0.22, 2.30, 0.64, 30
    rnd = random.Random(23)
    K = 7
    keys = sorted((2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / K, 1.0 + rnd.uniform(-0.08, 0.05)) for k in range(K))
    def kr(t):
        t %= 2 * math.pi
        ks = keys + [(keys[0][0] + 2 * math.pi, keys[0][1])]
        prev = (keys[-1][0] - 2 * math.pi, keys[-1][1])
        for a1, r1 in ks:
            if t <= a1:
                a0, r0 = prev
                return r0 + (r1 - r0) * (t - a0) / (a1 - a0)
            prev = (a1, r1)
        return 1.0
    base = superellipse(W / 2, H / 2, 3.0, n, phase=0.11)
    outer = []
    for i, p in enumerate(base):
        r = kr(0.11 + 2 * math.pi * i / n)
        outer.append(Vector((p.x * (1 + (r - 1) * 0.6), p.y * (1 + (r - 1) * 2.0))))
    face = superellipse(FW / 2, FH / 2, 7.0, n, phase=0.11)
    fz = D - 0.04
    prof = [(-0.03, 0.0, 0.0), (0.0, D * 0.58, 0.018), (0.26, D - 0.006, 0.012), (0.66, D, 0.005), (1.0, fz, 0.0)]
    rings = []
    for s, z, zj in prof:
        rr = []
        for i in range(n):
            p = outer[i].lerp(face[i], s) if s >= 0 else outer[i] * (1 - s * 0.6)
            rr.append((p.x, p.y, z + rnd.uniform(-zj, zj)))
        rings.append(rr)
    def cf(b, i):
        y = rings[b][i][1] + rings[b + 1][i][1]
        if b == 0:
            return PAL["iceunder"] if y < -0.2 else PAL["iceside"]
        if b == 1:
            return PAL["icetop"] if y > -0.1 else PAL["icerim"]
        return PAL["icerim"]
    M = Mesh()
    M.loft(rings, cf, PAL["frost"], PAL["iceback"])
    o = M.finish("SM_IceSlab", mat("M_Climb2_Ice", ice=True), sharp=25)
    return [o, empty("Text_QSlab", (0, 0, fz), face_w=FW, face_h=FH)]


# ------------------------------------------------------------------ 4) crampon
def crampon():
    M = Mesh()
    plate = [(0.0, 0.150), (0.042, 0.135), (0.055, 0.06), (0.048, -0.07), (0.040, -0.125), (0.0, -0.140),
             (-0.040, -0.125), (-0.048, -0.07), (-0.055, 0.06), (-0.042, 0.135)]          # (x, z) footprint
    M.prism(plate, -0.022, 0.0, PAL["plate"], PAL["plateside"], m=AXIS_Y)                # local z -> glTF y
    studs = [(0.032, 0.10), (-0.032, 0.10), (0.036, 0.0), (-0.036, 0.0), (0.028, -0.10), (-0.028, -0.10)]
    for x, z in studs:                                                                      # fat rounded blunt studs
        M.lathe([(0.020, -0.014), (0.017, -0.040), (0, -0.054)], 6,
                lambda b, i: PAL["stud"] if b == 1 else PAL["studside"], at=(x, 0, z), m=AXIS_Y)
    for z in (0.075, -0.080):                                                              # two strap loops over the boot
        U = [(0.056 * math.cos(math.pi * k / 6), 0.056 * math.sin(math.pi * k / 6) - 0.014) for k in range(7)]
        U += [(0.043 * math.cos(math.pi * k / 6), 0.043 * math.sin(math.pi * k / 6) - 0.014) for k in range(6, -1, -1)]
        M.prism(U, z - 0.013, z + 0.013, PAL["strap"], PAL["strap"])
    o = M.finish("SM_Crampon", mat("M_Climb2_Crampon"), sharp=40)
    return [o, empty("Sole", (0, 0, 0))]


def patch_factor(path):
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
    open(path, "wb").write(b[:8] + struct.pack("<I", 12 + 8 + len(js) + len(rest)) + struct.pack("<I", len(js)) + b"JSON" + js + rest)


report = {}
for fname, fn in [("climb2-icetool", icetool), ("climb2-iceanswer", icepatch), ("climb2-iceanswer-crack", icepatch_crack),
                  ("climb2-iceslab", iceslab), ("climb2-crampon", crampon)]:
    objs = fn()
    c = bpy.data.collections.new(fname); bpy.context.scene.collection.children.link(c)
    for o in objs:
        c.objects.link(o)
    bpy.context.view_layer.update()
    report[fname] = {"tris": {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs if o.type == "MESH"}}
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
    for o in objs:
        o["glb_name"] = o.name
        o.name = o.name + "__" + fname.replace("climb2-", "")
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("@@JSON@@" + json.dumps(report))
