"""Review sheet of the world-4 ice kit on a blue ice wall under a cool bright light:
  <out>-game.png  straight on from ~6 m (the game's side view): the ice question slab, three frosted answer patches below
                  it (left one cracked open with a water drop marker at WaterOut), a tool biting into the right patch.
  <out>-close.png the ice tool (side and 3/4), the crampon, a cracked patch close up.
  <out>.png       both stacked.
blender -b <ice.blend> --factory-startup -P ice_render.py -- <out.png> [--res 1600]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1600
sc = bpy.context.scene
for c in list(sc.collection.children):
    c.hide_render = True


def B(x, y, z):
    return Vector((x, -z, y))


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def src(name):
    return next(o for o in bpy.data.objects if o.get("glb_name") == name)


def tinted(o, hexcol):
    m = o.data.materials[0].copy(); nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); ca = next(n for n in nt.nodes if n.type == "VERTEX_COLOR")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0; mix.inputs["A"].default_value = srgb(hexcol)
    nt.links.new(ca.outputs["Color"], mix.inputs["B"]); nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    return m


TM = {}


def put(name, pos, rot=Matrix(), scale=1.0, tint=None):
    s = src(name)
    o = bpy.data.objects.new(name + "_r", s.data); sc.collection.objects.link(o)
    if tint:
        if tint not in TM:
            TM[tint] = tinted(s, tint)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = TM[tint]
    # rot is a glTF-space rotation; convert to Blender: C = glTF->Blender basis change
    C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    R = C @ rot.to_3x3() @ C.inverted()
    o.matrix_world = Matrix.Translation(B(*pos)) @ R.to_4x4() @ Matrix.Scale(scale, 4)
    return o


def tool(pos, rot, tint):
    put("SM_IceTool", pos, rot); put("SM_IceToolGrip", pos, rot, tint=tint)


def clear():
    for o in [o for o in sc.collection.objects if "_r" in o.name]:
        bpy.data.objects.remove(o)


ice = bpy.data.materials.new("IceWall")
bs = next(n for n in ice.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value = srgb("#a9d2ea"); bs.inputs["Roughness"].default_value = 0.4
me = bpy.data.meshes.new("Wall"); me.from_pydata([(-8, 0, -4), (8, 0, -4), (8, 0, 8), (-8, 0, 8)], [], [(0, 1, 2, 3)])
me.materials.append(ice); wall = bpy.data.objects.new("Wall", me); sc.collection.objects.link(wall)
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.6; sun.color = (0.95, 0.98, 1.0); sun.angle = math.radians(4)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(58), 0, math.radians(-40))
sc.world = bpy.data.worlds.new("W")
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = srgb("#bcd8f0"); bg.inputs["Strength"].default_value = 0.8
cd = bpy.data.cameras.new("Cam"); co = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = RES, RES * 9 // 16
tmp = OUT[:-4]


def shot(loc, tgt, out, lens):
    co.location = B(*loc); co.rotation_euler = (B(*tgt) - B(*loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens; sc.render.filepath = out; bpy.ops.render.render(write_still=True)


def drop(pos):
    import bmesh
    m = bpy.data.meshes.new("drop_r"); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.03); bm.to_mesh(m); bm.free()
    mt = bpy.data.materials.new("water"); b = next(n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = srgb("#3aa0e0"); m.materials.append(mt)
    o = bpy.data.objects.new("drop_r", m); sc.collection.objects.link(o); o.location = B(*pos)


# game view
put("SM_IceSlab", (0, 1.55, 0))
put("SM_IcePatchCrack", (-0.85, 0.65, 0)); put("SM_IcePatch", (0.0, 0.65, 0)); put("SM_IcePatch", (0.85, 0.65, 0))
wo = src("WaterOut"); w = Vector((wo.location.x, wo.location.z, -wo.location.y))
drop((-0.85 + w.x, 0.65 + w.y - 0.03, w.z + 0.02))
# a tool biting into the right patch: pick into the face (tool turned so the pick points -z), grip hanging below
bite = Matrix.Rotation(math.radians(180), 4, "Y") @ Matrix.Rotation(math.radians(-25), 4, "X")
tool((0.85, 0.40, 0.33), bite, "#ff5d8f")
shot((0.0, 1.2, 6.0), (0.0, 1.05, 0.0), tmp + "-game.png", 35)

# close-ups
clear()
tool((-0.50, 0.02, 0.35), Matrix.Rotation(math.radians(90), 4, "Y"), "#ff5d8f")        # side view (pick to the right)
tool((-0.12, 0.02, 0.40), Matrix.Rotation(math.radians(40), 4, "Y") @ Matrix.Rotation(math.radians(-20), 4, "X"), "#22c55e")
put("SM_Crampon", (0.25, 0.12, 0.45), Matrix.Rotation(math.radians(150), 4, "X") @ Matrix.Rotation(math.radians(-30), 4, "Y"))
put("SM_IcePatchCrack", (0.78, 0.02, 0))
shot((0.12, 0.25, 2.1), (0.12, 0.12, 0.2), tmp + "-close.png", 40)


def load(p):
    im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)


def save(arr, path):
    img = bpy.data.images.new("s", arr.shape[1], arr.shape[0], alpha=True)
    img.pixels.foreach_set(arr.ravel()); img.filepath_raw = path; img.file_format = "PNG"; img.save()


g, c = load(tmp + "-game.png"), load(tmp + "-close.png")
save(np.concatenate([c, np.ones((24, g.shape[1], 4), np.float32), g], axis=0), OUT)
print("@@JSON@@{\"out\": \"%s\"}" % OUT.replace("\\", "/"))
