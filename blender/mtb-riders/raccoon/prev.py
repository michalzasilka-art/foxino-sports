# prev.py <decoded.glb> <outprefix> <clip@frame,...> [view=side|front34|chase|top] [res] : EEVEE previews of a ride file
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-foxface')
from cliputil import setclip
a = sys.argv[sys.argv.index('--') + 1:]
glb, outp, shots = a[0], a[1], a[2].split(',')
views = (a[3] if len(a) > 3 else 'side').split('+'); res = int(a[4]) if len(a) > 4 else 700
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
for o in sc.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.78, 0.84, 0.9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (0.8, 0.2, 0.9); sun.data.energy = 3.2
bpy.ops.mesh.primitive_plane_add(size=6); gp = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.45, 0.52, 0.36, 1); gp.data.materials.append(m)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = res; sc.render.resolution_y = res
V = {'side': ((2.6, 0.0, 0.5), (0, 0, 0.45), 40), 'side_r': ((-2.6, 0.0, 0.5), (0, 0, 0.45), 40), 'front34': ((1.3, -1.8, 0.85), (0, 0, 0.45), 45),
     'chase': ((0.0, 2.4, 1.2), (0, -0.1, 0.4), 45), 'top': ((0.01, 0.0, 3.0), (0, 0, 0.4), 40), 'back34': ((-1.2, 1.9, 0.9), (0, 0, 0.45), 45), 'front': ((0, -2.6, 0.55), (0, 0, 0.45), 42), 'fside': ((1.3, 0.0, 0.25), (0, 0, 0.22), 50), 'ftop': ((0.01, 0.0, 1.7), (0, 0, 0.2), 45), 'ffront': ((0.0, -1.5, 0.35), (0, 0, 0.25), 50), 'head': ((0.9, -0.9, 0.95), (0.0, 0.05, 0.85), 70)}
for sh in shots:
    clip, fr = sh.split('@'); setclip(clip, int(fr))
    for v in views:
        loc, tgt, lens = V[v]
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        sc.render.filepath = f'{outp}_{clip}{fr}_{v}.png'; bpy.ops.render.render(write_still=True)
