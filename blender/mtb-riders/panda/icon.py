# icon.py: the 96x96 head icon (transparent, 3/4 front, helmet on, head and shoulders like head-hare.webp).
#   blender -b --factory-startup -P icon.py -- <decoded ride.glb> <out.webp> [clip=stand] [frame=0]
# Renders at 384 px (EEVEE, film transparent, bike hidden) and scales down to 96 for clean edges.
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT = a[0], a[1]; CLIP = a[2] if len(a) > 2 else 'stand'; FR = int(a[3]) if len(a) > 3 else 0
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=GLB)
act = bpy.data.actions[CLIP]
for o in sc.objects:
    ad = o.animation_data
    if not ad: continue
    sl = [s for s in act.slots if s.identifier == 'OB' + o.name]
    ad.action = act if sl else None
    if sl: ad.action_slot = sl[0]
sc.frame_set(FR)
body = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)][0]
for o in sc.objects:
    if o.type == 'MESH' and o is not body: o.hide_render = True
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
hd = arm.matrix_world @ arm.pose.bones['mixamorig:Head'].head
top = arm.matrix_world @ arm.pose.bones['mixamorig:HeadTop_End'].head if 'mixamorig:HeadTop_End' in arm.pose.bones else hd + Vector((0, 0, 0.25))
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 384
w = bpy.data.worlds.new('iw'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.85, 0.88, 0.92, 1); bg.inputs[1].default_value = 0.95
sun = bpy.data.objects.new('isun', bpy.data.lights.new('isun', 'SUN')); sc.collection.objects.link(sun)
sun.rotation_euler = (0.9, 0.0, -0.6); sun.data.energy = 2.0
# the rider faces -Y (Blender); 3/4 front from her right-front, about at eye height
tgt = hd + (top - hd) * 0.33
cam = bpy.data.objects.new('icam', bpy.data.cameras.new('icam')); sc.collection.objects.link(cam); sc.camera = cam
d = Vector((-0.45, -1.0, 0.10)).normalized()
cam.location = tgt + d * 0.98
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 85
cam.data.sensor_width = 36
cam.data.shift_y = 0.0
tmp = os.path.splitext(OUT)[0] + '_384.png'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(tmp); im.scale(96, 96)
im.file_format = 'WEBP'; im.filepath_raw = OUT
sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.quality = 90
im.save_render(OUT, scene=sc)
if not os.environ.get('ICON_KEEP'): os.remove(tmp)
print('ICON_DONE', OUT, os.path.getsize(OUT))
