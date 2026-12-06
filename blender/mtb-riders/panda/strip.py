# strip.py: one clip as a strip of side-view frames (decoded ride GLB): blender -b -P strip.py -- <glb> <clip> <n> <out.png> [view=side|front|top]
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, CLIP, N, OUT = a[0], a[1], int(a[2]), a[3]; VIEW = a[4] if len(a) > 4 else 'side'
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=GLB)
for o in sc.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
act = bpy.data.actions[CLIP]
for o in sc.objects:
    ad = o.animation_data
    if not ad: continue
    sl = [s for s in act.slots if s.identifier == 'OB' + o.name]
    ad.action = act if sl else None
    if sl: ad.action_slot = sl[0]
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('pw'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.86, 0.92, 1)
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (0.7, 0.1, 0.9); sun.data.energy = 3
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
V = {'side': ((1.75, -0.08, 0.6), (0, -0.08, 0.52)), 'front': ((0.0, -1.9, 0.75), (0, 0, 0.55)), 'top': ((0.6, -0.9, 1.9), (0, -0.05, 0.55)),
     'side3': ((1.3, -1.0, 0.85), (0, -0.05, 0.55))}[VIEW]
cam.location = V[0]; cam.rotation_euler = (Vector(V[1]) - Vector(V[0])).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 50
sc.render.resolution_x = sc.render.resolution_y = 300
f0, f1 = act.frame_range; tiles = []
for i in range(N):
    f = f0 + (f1 - f0) * i / max(1, N - 1); sc.frame_set(int(round(f)))
    sc.render.filepath = OUT + f'_t{i}.png'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath); tiles.append(np.array(im.pixels[:]).reshape(300, 300, 4)); bpy.data.images.remove(im); os.remove(sc.render.filepath)
strip = np.concatenate(tiles, axis=1)
img = bpy.data.images.new('st', strip.shape[1], 300, alpha=True); img.pixels = strip.ravel(); img.filepath_raw = OUT; img.file_format = 'PNG'; img.save()
print('STRIP_DONE')
