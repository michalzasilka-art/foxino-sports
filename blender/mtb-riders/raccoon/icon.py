# icon.py <decoded ride glb> <out.webp> <out_big.png> [yaw_deg] [scale] [dy] : 96x96 head icon, transparent, 3/4 front, helmet on
import bpy, sys, math
from mathutils import Vector
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-foxface')
from cliputil import setclip
a = sys.argv[sys.argv.index('--') + 1:]
yaw = math.radians(float(a[3]) if len(a) > 3 else 28); osc = float(a[4]) if len(a) > 4 else 0.44; dy = float(a[5]) if len(a) > 5 else 0.0
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=a[0]); setclip('stand', 0)
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
for o in sc.objects:
    if o.type == 'MESH' and o.find_armature() is None: o.hide_render = True
bpy.context.view_layer.update()
pb = arm.pose.bones
H = arm.matrix_world @ pb['mixamorig:Head'].head; Tp = arm.matrix_world @ pb['mixamorig:HeadTop_End'].head; N = arm.matrix_world @ pb['mixamorig:Neck'].head
up = (Tp - H).normalized()
fwd = (arm.matrix_world.to_3x3() @ pb['mixamorig:Head'].matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
fwd = (fwd - fwd.dot(up) * up).normalized()
side = up.cross(fwd).normalized()
ctr = H + (Tp - H) * 0.42 + up * dy
d = (fwd * math.cos(yaw) + side * math.sin(yaw)).normalized()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = osc
cam.location = ctr + d * 2.0; cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
# keep the camera up close to the head's up
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.85
for rot, en in (((0.6, 0.1, 0.4), 2.6), ((1.2, 0.0, -2.4), 1.0)):
    L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(L); L.rotation_euler = rot; L.data.energy = en
    L.rotation_euler = (d.to_track_quat('Z', 'Y').to_euler()); L.rotation_euler.rotate_axis('X', rot[0] * 0.5); L.rotation_euler.rotate_axis('Y', rot[2] * 0.3)
sc.render.resolution_x = sc.render.resolution_y = 384; sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = a[2]; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(a[2]); im.scale(96, 96)
im.filepath_raw = a[1]; im.file_format = 'WEBP'
try: sc.render.image_settings.quality = 90
except Exception: pass
im.save()
print('ICON saved', a[1])
