# fshot.py: face close-ups of the Body (head bone framed) in a pose, with face-key values
# blender -b face.blend -P fshot.py -- out.png "MouthClosed=1,EyesClosed=0.15" [clip@frame|rest] [view: front|side|q34|up] [res]
import bpy, sys, math
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from cliputil import setclip
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; keys = dict((kv.split('=')[0], float(kv.split('=')[1])) for kv in a[1].split(',') if '=' in kv) if len(a) > 1 else {}
pose = a[2] if len(a) > 2 else 'rest'; view = a[3] if len(a) > 3 else 'front'; res = int(a[4]) if len(a) > 4 else 640
sc = bpy.context.scene
b = bpy.data.objects['Body']; arm = bpy.data.objects['Foxino']
if b.data.shape_keys:
    for kb in b.data.shape_keys.key_blocks[1:]: kb.value = keys.get(kb.name, 0.0)
if pose != 'rest':
    clip, fr = pose.split('@'); setclip(clip, fr)
else:
    setclip(None)
    sc.frame_set(0)
bpy.context.view_layer.update()
pb = arm.pose.bones['mixamorig:Head']
Hm = arm.matrix_world @ pb.matrix
hc = Hm @ Vector((0, 0.06, 0))          # middle of the head (bone y = up the head)
# the face direction in the world: Body canonical -Y
fw = (b.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
# follow the head's own turn: head bone matrix relative to rest
rest = arm.matrix_world @ arm.data.bones['mixamorig:Head'].matrix_local
rot = (Hm.to_3x3() @ rest.to_3x3().inverted())
fw = (rot @ fw).normalized(); upv = (rot @ Vector((0, 0, 1))).normalized()
side = fw.cross(upv).normalized()
dirs = {'front': fw, 'side': (fw * 0.25 + side).normalized(), 'q34': (fw + side * 0.8).normalized(), 'up': (fw - upv * 0.6).normalized(), 'low': (fw + upv * -0.35 + side * 0.3).normalized(), 'high': (fw + upv * 0.5).normalized()}
d = dirs[view]
cam = bpy.data.cameras.new('fc'); co = bpy.data.objects.new('fc', cam); sc.collection.objects.link(co); sc.camera = co
cam.lens = 90; dist = float(a[5]) if len(a) > 5 else 0.75
co.location = hc + d * dist
co.rotation_euler = (hc - co.location).to_track_quat('-Z', 'Y').to_euler()
cam.clip_start = 0.01
for o in sc.objects:
    if o.type == 'MESH' and o != b: o.hide_render = True
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.55, 0.62, 0.72, 1); bg.inputs[1].default_value = 0.9
L = bpy.data.lights.new('key', 'SUN'); L.energy = 3.2; lo = bpy.data.objects.new('key', L); sc.collection.objects.link(lo)
lo.rotation_euler = (math.radians(50), 0, math.radians(-30))
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = sc.render.resolution_y = res; sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
print('SHOT', out)
