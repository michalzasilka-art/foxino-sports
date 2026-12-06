# ot_icon.py - the menu head icon (96x96, transparent, 3/4 front, helmet on), framed like head-hare.webp.
#   blender -b --factory-startup -P ot_icon.py -- <decoded ride glb> <out.webp> [yaw_deg=28]
# Rest (bind) pose, hides the bike, frames the head-and-helmet vertices (skin weight mostly Head / Neck) with an
# orthographic camera, renders 384 px with a transparent film (EEVEE, Standard view) and scales to 96 px.
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/c-wt/blender/mtb-ready')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
import rd_pose
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
glb, out = a[0], a[1]; yaw = math.radians(float(a[2]) if len(a) > 2 else 28)
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
rd_pose.set_action(sc, 'stand'); sc.frame_set(0)
for o in sc.objects:
    if o.type == 'ARMATURE': o.data.pose_position = 'REST'    # the bind pose: head upright, looking ahead
bpy.context.view_layer.update()
body = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)][0]
for o in sc.objects:
    if o.type == 'MESH' and o != body: o.hide_render = True
dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
mw = body.matrix_world
gid = {g.index: g.name for g in body.vertex_groups}
pts = []
for v, v0 in zip(me.vertices, body.data.vertices):
    gs = sorted(v0.groups, key=lambda g: -g.weight)
    if gs and gid[gs[0].group].endswith(('Head', 'Neck', 'HeadTop_End')): pts.append(mw @ v.co)
P = np.array([p[:] for p in pts]); ev.to_mesh_clear()
c = Vector(P.mean(0))
# camera: 3/4 front (the rider faces -Y), slightly above
d = Vector((math.sin(yaw), -math.cos(yaw), 0.18)).normalized()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
rot = (-d).to_track_quat('-Z', 'Y')
R = rot.to_matrix()
loc = R.transposed() @ np.array([Vector(p) - c for p in P]).T if False else None
xs = []; ys = []
for p in P:
    q = R.transposed() @ (Vector(p) - c); xs.append(q.x); ys.append(q.y)
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
# like the hare icon: helmet top near the top edge, the face fills the height, a bit of shoulder at the bottom
size = max(x1 - x0, y1 - y0) * 1.12
cy = y1 - size / 2 + size * 0.035
cx = (x0 + x1) / 2
cam.location = c + R @ Vector((cx, cy, 0)) + d * 2.0
cam.rotation_euler = rot.to_euler(); cam.data.ortho_scale = size; cam.data.clip_end = 10
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.85, 0.88, 0.92, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.rotation_euler = (0.9, 0.0, 0.5); sun.data.energy = 2.6
sc.render.resolution_x = sc.render.resolution_y = 384; sc.render.resolution_percentage = 100
big = out.replace('.webp', '_384.png')
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = big; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(big); im.scale(96, 96)
s = sc.render.image_settings; s.file_format = 'WEBP'; s.color_mode = 'RGBA'; s.quality = 90
im.save_render(filepath=out, scene=sc)
print('ICON_DONE', out, os.path.getsize(out))
