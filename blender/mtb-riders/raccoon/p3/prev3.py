# prev3.py -- <decoded.glb> <outprefix> <clip@frame,...> [views a+b] [res] [hide_body 0/1]
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/b-wt3/blender/mtb-foxface')
from cliputil import setclip
a = sys.argv[sys.argv.index('--') + 1:]
glb, outp, shots = a[0], a[1], a[2].split(',')
views = (a[3] if len(a) > 3 else 'side').split('+'); res = int(a[4]) if len(a) > 4 else 600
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
     'chase': ((0.0, 2.4, 1.2), (0, -0.1, 0.4), 45), 'top': ((0.01, 0.0, 3.0), (0, 0, 0.4), 40), 'back34': ((-1.2, 1.9, 0.9), (0, 0, 0.45), 45), 'front': ((0, -2.6, 0.55), (0, 0, 0.45), 42),
     'cside': ((1.3, 0.0, 0.45), (0, 0, 0.42), 45), 'cside_r': ((-1.3, 0.0, 0.45), (0, 0, 0.42), 45), 'ctop': ((0.01, 0.0, 1.8), (0, 0, 0.35), 45),
     'cfront': ((0.0, -1.5, 0.6), (0, 0, 0.42), 45), 'cback': ((0.0, 1.5, 0.6), (0, 0, 0.42), 45), 'lowleg': ((0.9, 0.5, 0.3), (0, 0, 0.25), 45), 'lowleg_r': ((-0.9, 0.5, 0.3), (0, 0, 0.25), 45),
     'head': ((0.9, -0.9, 0.95), (0.0, 0.05, 0.85), 70)}
for sh in shots:
    clip, fr = sh.split('@'); setclip(clip, int(fr))
    for v in views:
        if v.startswith('B'):   # B<bone>~dx~dy~dz~lens : camera offset from a bone's head
            _, bn, dx, dy, dz, ln = v.split('~')
            arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
            tg = arm.matrix_world @ arm.pose.bones['mixamorig:' + bn].head
            loc, tgt, lens = tuple(tg + Vector((float(dx), float(dy), float(dz)))), tuple(tg), float(ln)
        else:
            loc, tgt, lens = V[v]
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        vn = v.split('~')[1] + v.split('~')[2] if v.startswith('B') else v
        sc.render.filepath = f'{outp}_{clip}{fr}_{vn}.png'; bpy.ops.render.render(write_still=True)
