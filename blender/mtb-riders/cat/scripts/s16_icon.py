# s16_icon.py: head icon (96x96 webp, transparent, 3/4 front, helmet on) + head close-up preview from a decoded ride GLB.
#   blender -b --factory-startup -P s16_icon.py -- <decoded.glb> <icon.webp> <closeup.png> [az_deg=28] [frame=1.0]
import bpy, sys, math
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import rd_pose
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
glb, icon, close = a[0], a[1], a[2]; az = math.radians(float(a[3]) if len(a) > 3 else 28); fr = float(a[4]) if len(a) > 4 else 1.0
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
for n in ('frame', 'fork_bars', 'wheel_front', 'wheel_rear', 'crank', 'pedal_L', 'pedal_R'):
    for o in bpy.data.objects[n].children_recursive + [bpy.data.objects[n]]: o.hide_render = True
for o in sc.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
# bind pose (head upright, looking ahead): no action, pose bones at rest
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
hd = arm.matrix_world @ arm.pose.bones['mixamorig:Head'].head; ht = arm.matrix_world @ arm.pose.bones['mixamorig:HeadTop_End'].head
# face direction: the head's forward (body faces -Y in Blender; take the head bone's frame)
Rh = (arm.matrix_world @ arm.pose.bones['mixamorig:Head'].matrix).to_quaternion()
c = hd + (ht - hd) * 0.42
fwd = Vector((0, -1, 0)); fwd = (Rh @ Rh.inverted() @ fwd)
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.9, 0.93, 1.0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
def light(name, kind, loc, energy, size=1.0):
    L = bpy.data.lights.new(name, kind); L.energy = energy
    if kind == 'AREA': L.size = size
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = c + Vector(loc)
    o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
light('key', 'AREA', (0.6, -0.8, 0.5), float(__import__('os').environ.get('KEY', 22)), 0.8); light('fill', 'AREA', (-0.8, -0.5, 0.1), 8, 1.0); light('rim', 'AREA', (0.2, 0.7, 0.6), 14, 0.6)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
d = Vector((math.sin(az), -math.cos(az), 0.06)).normalized()
cam.data.lens = 85
def shoot(path, res, dist, fmt, transparent, ofs=Vector()):
    cam.location = c + ofs + d * dist; cam.rotation_euler = ((c + ofs) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = sc.render.resolution_y = res; sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = fmt; sc.render.image_settings.color_mode = 'RGBA'
    if fmt == 'WEBP': sc.render.image_settings.quality = 95
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
shoot(close, 900, 0.75 * fr, 'PNG', False)
tmp = close.replace('.png', '_icon384.png')
shoot(tmp, 384, float(__import__('os').environ.get('IDIST', 0.62)) * fr, 'PNG', True, Vector((0, 0, float(__import__('os').environ.get('IZ', -0.01)))))
im = bpy.data.images.load(tmp); im.scale(96, 96)
im.filepath_raw = icon; im.file_format = 'WEBP'; im.save()
print('ICON_DONE', icon)
