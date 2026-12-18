"""Colour review sheet of climb2-holds (EEVEE, vertex colours): the six holds and the answer hold on a rock-grey wall,
the seven break pieces flying apart, and a phone-size strip (each hold at about 40 px).
blender -b <climb2-holds.blend> --factory-startup -P hd_render.py -- <out.png> [--res 1080]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1080
sc = bpy.context.scene
for c in list(sc.collection.children):                     # the build's collections stay, only placed copies render
    c.hide_render = True


def B(u, v, w):
    return Vector((u, -w, v))


# cel look like the game: one crisp shadow step (lit x1, shadow x0.42 -> rim #1f4fd8 / #13308a) + inverted-hull outline
TOON = bpy.data.materials.new("Toon")
_n = TOON.node_tree.nodes; _l = TOON.node_tree.links
for _x in list(_n):
    if _x.type != "OUTPUT_MATERIAL":
        _n.remove(_x)
_out = next(x for x in _n if x.type == "OUTPUT_MATERIAL")
_vc = _n.new("ShaderNodeVertexColor"); _vc.layer_name = "Col"
_ge = _n.new("ShaderNodeNewGeometry")                      # N.L with a fixed light (upper left, front), like a game toon shader
_bw = _n.new("ShaderNodeVectorMath"); _bw.operation = "DOT_PRODUCT"
_bw.inputs[1].default_value = Vector((-0.42, -0.62, 0.66)).normalized()
_l.new(_ge.outputs["Normal"], _bw.inputs[0])
_rp = _n.new("ShaderNodeValToRGB"); _rp.color_ramp.interpolation = "CONSTANT"
_rp.color_ramp.elements[0].color = (0.42, 0.44, 0.52, 1); _rp.color_ramp.elements[1].position = 0.12
_rp.color_ramp.elements[1].color = (1, 1, 1, 1); _l.new(_bw.outputs["Value"], _rp.inputs[0])
_mx = _n.new("ShaderNodeMix"); _mx.data_type = "RGBA"; _mx.blend_type = "MULTIPLY"; _mx.inputs[0].default_value = 1.0
_l.new(_vc.outputs["Color"], _mx.inputs[6]); _l.new(_rp.outputs[0], _mx.inputs[7])
_em = _n.new("ShaderNodeEmission"); _l.new(_mx.outputs[2], _em.inputs[0]); _l.new(_em.outputs[0], _out.inputs[0])
LINE = bpy.data.materials.new("Outline")
LINE.use_backface_culling = True
_n = LINE.node_tree.nodes
for _x in list(_n):
    if _x.type != "OUTPUT_MATERIAL":
        _n.remove(_x)
_em = _n.new("ShaderNodeEmission"); _em.inputs[0].default_value = (0.012, 0.014, 0.03, 1)
LINE.node_tree.links.new(_em.outputs[0], next(x for x in _n if x.type == "OUTPUT_MATERIAL").inputs[0])
for _me in {o.data for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("SM_")}:
    _me.materials.clear(); _me.materials.append(TOON); _me.materials.append(LINE)


def place(name, u, v, rot=None, scale=1.0):
    src = bpy.data.objects[name]
    o = bpy.data.objects.new(name + "_r", src.data)
    sc.collection.objects.link(o)
    o.location = B(u, v, 0)
    o.scale = (scale,) * 3
    if rot:
        o.rotation_euler = rot
    m = o.modifiers.new("Hull", "SOLIDIFY")                 # inverted hull, as the game will draw it
    m.thickness = 0.006 * scale; m.offset = 1.0; m.use_flip_normals = True; m.use_rim = False; m.material_offset = 1
    m.use_even_offset = False                               # a game hull pushes a fixed distance along the normal
    return o


def look(lay, cam_loc, tgt, lens, res, out):
    for o in [o for o in sc.collection.objects if o.name.endswith("_r")]:
        bpy.data.objects.remove(o)
    for args in lay:
        place(*args)
    cam = sc.camera
    cam.location = cam_loc
    cam.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


# wall, light, camera
_me = bpy.data.meshes.new("Wall"); _me.from_pydata([(-3, 0, -3), (3, 0, -3), (3, 0, 3), (-3, 0, 3)], [], [(0, 1, 2, 3)])
wall = bpy.data.objects.new("Wall", _me); sc.collection.objects.link(wall)
wm = bpy.data.materials.new("Rock")
bs = next(n for n in wm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bs.inputs["Base Color"].default_value = (0.16, 0.17, 0.15, 1); bs.inputs["Roughness"].default_value = 0.9
wall.data.materials.append(wm)
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.2; sun.color = (1.0, 0.93, 0.82); sun.angle = math.radians(8)
so = bpy.data.objects.new("Sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(38), 0, math.radians(-32))
sc.world = bpy.data.worlds.new("W")
bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.55, 0.68, 0.80, 1); bg.inputs["Strength"].default_value = 0.9
_wn = sc.world.node_tree; _lp = _wn.nodes.new("ShaderNodeLightPath"); _bg2 = _wn.nodes.new("ShaderNodeBackground")
_bg2.inputs["Color"].default_value = (0.55, 0.68, 0.80, 1); _ms = _wn.nodes.new("ShaderNodeMixShader")
_wo = next(n for n in _wn.nodes if n.type == "OUTPUT_WORLD")
_wn.links.new(_lp.outputs["Is Camera Ray"], _ms.inputs[0]); _wn.links.new(bg.outputs[0], _ms.inputs[1]); _wn.links.new(_bg2.outputs[0], _ms.inputs[2])
_wn.links.new(_ms.outputs[0], _wo.inputs[0])
cd = bpy.data.cameras.new("Cam"); co = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = False

tmp = OUT[:-4]
# 1) the set, close up, 3/4 from below-left like the game camera
lay = [("SM_Hold_Jug", -0.42, 0.42), ("SM_Hold_Edge", 0.0, 0.42), ("SM_Hold_Sloper", 0.42, 0.42),
       ("SM_Hold_Pinch", -0.42, 0.05), ("SM_Hold_Bar", 0.0, 0.05), ("SM_Hold_Crimp", 0.42, 0.05),
       ("SM_Hold_Answer", -0.27, -0.38), ("SM_Hold_AnswerRing", -0.27, -0.38)]
# break pieces: spread out from their own centres, tumbling
for k in range(7):
    o = bpy.data.objects.get("SM_HoldBreak_%d" % k)
    if not o:
        continue
    c = sum((Vector(b) for b in o.bound_box), Vector()) / 8
    d = Vector((c.x, c.z))
    d = d.normalized() if d.length > 1e-6 else Vector((1, 0))
    lay.append(("SM_HoldBreak_%d" % k, 0.33 + d.x * 0.07, -0.42 + d.y * 0.07 - 0.02 * k % 3 * 0.02,
                Euler((0.25 * ((k * 37) % 5 - 2), 0.3 * ((k * 53) % 5 - 2), 0.2 * ((k * 17) % 5 - 2)))))
look(lay, (-0.35, -1.75, -0.15), (0.0, 0.0, 0.02), 50, (RES, RES), tmp + "-set.png")
# 2) phone strip: the same holds at their real size from 4.5 m (about 40 px each on a 1080 px wide image)
lay2 = [("SM_Hold_Jug", -1.25, 0), ("SM_Hold_Edge", -0.75, 0), ("SM_Hold_Sloper", -0.25, 0), ("SM_Hold_Pinch", 0.25, 0),
        ("SM_Hold_Bar", 0.75, 0), ("SM_Hold_Crimp", 1.25, 0)]
look(lay2, (0.0, -4.5, -0.6), (0, 0, 0), 32, (RES, RES // 5), tmp + "-phone.png")


def load(p):
    im = bpy.data.images.load(p)
    return np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)


a, b = load(tmp + "-set.png"), load(tmp + "-phone.png")
sheet = np.concatenate([b, a], axis=0)                  # (bottom rows first: the phone strip goes under the set)
img = bpy.data.images.new("sheet", RES, sheet.shape[0], alpha=True)
img.pixels.foreach_set(sheet.ravel()); img.filepath_raw = OUT; img.file_format = "PNG"; img.save()
print("@@JSON@@{\"out\": \"%s\"}" % OUT.replace("\\", "/"))
