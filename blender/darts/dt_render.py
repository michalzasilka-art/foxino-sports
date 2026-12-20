"""Review sheets of the darts kit on a sunny garden lawn (warm sun, sky fill, lit like the game):
  <out>-kit.png    all five together: the stand with the board, three answer targets, the sign and three stuck darts,
                   plus the pieces laid out on the lawn (board, target, a big dart, sign) in front of it.
  <out>-scale.png  the assembled stand from the throw line side with a 1 m reference figure at the mat and one beside
                   the board, and a close-up of a dart with a 1 m figure for size.
  <out>-close.png  close-up of the board face, its targets, stuck darts and one dart in flight.
  <out>.png        all three side by side.
blender -b <darts.blend> --factory-startup -P dt_render.py -- <out.png> [--res 1080]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1080
sc = bpy.context.scene
for c in list(sc.collection.children):
    c.hide_render = True


def B(x, y, z):
    return Vector((x, -z, y))


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def obj(kind, name):
    return next(o for o in bpy.data.objects if o.get("glb_name") == name and o.name.endswith("__" + kind))


def tinted(o, hexcol):
    """a copy of o's material with the game's tint (base colour x vertex colour) for the preview"""
    m = o.data.materials[0].copy()
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    ca = next(n for n in nt.nodes if n.type == "VERTEX_COLOR")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0; mix.inputs["A"].default_value = srgb(hexcol)
    nt.links.new(ca.outputs["Color"], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    return m


TINT = {}


def put(kind, name, pos, rot=None, scale=1.0, tint=None):
    """place a render copy at glTF position pos (rot: glTF-space Euler-ish matrix)"""
    src = obj(kind, name)
    o = bpy.data.objects.new(name + "_r", src.data)
    sc.collection.objects.link(o)
    if tint:
        key = (src.data.name, tint)
        if key not in TINT:
            TINT[key] = tinted(src, tint)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = TINT[key]
    o.location = B(*pos); o.scale = (scale,) * 3
    if rot:
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot
    return o


def dart(pos, tint, rot=None, scale=1.0):
    for n in ("Tip", "Barrel", "Flight"):
        put("dart", n, pos, rot, scale, None if n == "Tip" else tint)


def figure(pos, h=1.0):
    """a plain 1 m reference figure (capsule body + head), grey-blue"""
    me = bpy.data.meshes.new("ref")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.16, radius2=0.13, depth=0.62)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.31))
    hd = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.17)
    bmesh.ops.translate(bm, verts=hd["verts"], vec=(0, 0, 0.83))
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("ref"); bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = srgb("#7f93b5"); me.materials.append(m)
    o = bpy.data.objects.new("ref_r", me); sc.collection.objects.link(o)
    o.location = B(*pos); o.scale = (h,) * 3
    return o


# lawn, sun, sky
_me = bpy.data.meshes.new("Lawn"); _me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
lawn = bpy.data.objects.new("Lawn", _me); sc.collection.objects.link(lawn)
lm = bpy.data.materials.new("Grass"); bs = next(n for n in lm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value = srgb("#7cc35a"); bs.inputs["Roughness"].default_value = 0.95
lawn.data.materials.append(lm)
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 4.0; sun.color = (1.0, 0.93, 0.80); sun.angle = math.radians(4)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
sc.world = bpy.data.worlds.new("W")
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = srgb("#a9d4f5"); bg.inputs["Strength"].default_value = 0.8
cd = bpy.data.cameras.new("Cam"); co = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = RES, RES
tmp = OUT[:-4]


def clear():
    for o in [o for o in sc.collection.objects if o.name.startswith(("ref_r",)) or o.name.endswith("_r") or "_r." in o.name]:
        bpy.data.objects.remove(o)


def shot(loc, tgt, out, lens=40):
    co.location = B(*loc)
    co.rotation_euler = (B(*tgt) - B(*loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def assembly(x0=0.0):
    """stand + board + three targets + sign + three stuck darts, the stand's origin at (x0, 0, 0)"""
    put("stand", "SM_Stand", (x0, 0, 0))
    put("board", "SM_Board", (x0, 1.73, 0))
    for (u, v), t in zip([(-0.25, 0.12), (0.22, 0.20), (0.02, -0.24)], ["#f5c542", "#f5c542", "#f5c542"]):
        put("target", "SM_Target", (x0 + u, 1.73 + v, 0.06)); put("target", "SM_TargetRim", (x0 + u, 1.73 + v, 0.06), tint=t)
    put("sign", "SM_Sign", (x0, 2.58, 0))
    # darts stuck in the board / a target: the tip 1 cm into the face, pointing -z, tilted a little
    for (u, v, zf, c, a) in [(-0.25, 0.12, 0.09, "#ff6b4a", 0.10), (0.31, -0.05, 0.06, "#3b82f6", -0.12), (0.02, -0.24, 0.09, "#9b5de5", 0.06)]:
        qb = (Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(-a, 4, "Z")).to_quaternion()   # about glTF x / y
        dart((x0 + u, 1.73 + v, zf - 0.01), c, rot=qb)


# sheet 1: the kit
LAY = Matrix.Rotation(math.radians(-90), 4, "X").to_quaternion()       # lie flat, face up (glTF +z -> up)
FLAT = Matrix.Rotation(math.radians(90), 4, "Z").to_quaternion()       # a dart lying along x
clear(); assembly()
put("board", "SM_Board", (-1.75, 0.0, 1.2), rot=LAY)
put("target", "SM_Target", (1.30, 0.0, 1.0), rot=LAY); put("target", "SM_TargetRim", (1.30, 0.0, 1.0), rot=LAY, tint="#f5c542")
put("target", "SM_Target", (1.72, 0.0, 1.25), rot=LAY); put("target", "SM_TargetRim", (1.72, 0.0, 1.25), rot=LAY, tint="#4cc9f0")
for c, z in [("#ff6b4a", 1.75), ("#3b82f6", 1.95), ("#9b5de5", 2.15)]:
    dart((0.95, 0.09, z), c, rot=FLAT, scale=2.0)
put("sign", "SM_Sign", (-0.95, 0.0, 1.9), rot=LAY)
shot((1.25, 1.9, 4.9), (-0.1, 1.15, 0.9), tmp + "-kit.png", lens=30)
dart((0.62, 1.42, 0.30), "#22c55e", rot=Matrix.Rotation(math.radians(-14), 4, "Z").to_quaternion(), scale=1.0)
shot((0.75, 1.95, 1.75), (0.05, 1.70, 0.05), tmp + "-close.png", lens=40)

# sheet 2: scale, 1 m figures
clear(); assembly()
figure((0.0, 0.012, 2.62)); figure((1.45, 0.0, 0.35))
dart((0.45, 0.025, 2.47), "#ff6b4a", rot=Matrix.Rotation(math.radians(90), 4, "Z").to_quaternion())
figure((-1.85, 0.0, 0.30))
shot((2.6, 1.7, 6.6), (0.0, 1.35, 0.6), tmp + "-scale.png", lens=30)


def load(p):
    im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)


def save(arr, path):
    img = bpy.data.images.new("s", arr.shape[1], arr.shape[0], alpha=True)
    img.pixels.foreach_set(arr.ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save()


gap = np.ones((RES, 24, 4), np.float32)
save(np.concatenate([load(tmp + "-kit.png"), gap, load(tmp + "-close.png"), gap, load(tmp + "-scale.png")], axis=1), OUT)
print("@@JSON@@{\"out\": \"%s\"}" % OUT.replace("\\", "/"))
