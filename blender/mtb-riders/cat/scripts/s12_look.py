# s12_look.py: renders of a decoded ride GLB: side / 3-4 views of chosen clip frames.
#   blender -b --factory-startup -P s12_look.py -- <decoded.glb> <out_prefix> <clip:frame,...> [views=side,q34] [res=500]
import bpy, sys, os, math
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import rd_pose
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
glb, pre, shots = a[0], a[1], a[2]
views = (a[3] if len(a) > 3 else 'side,q34').split(','); res = int(a[4]) if len(a) > 4 else 500
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
for o in sc.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
sc.render.engine = 'BLENDER_EEVEE'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.78, 0.84, 0.9, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.rotation_euler = (0.75, 0.15, 0.6); sun.data.energy = 3.0
bpy.ops.mesh.primitive_plane_add(size=30); gp = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.5, 0.33, 1); gp.data.materials.append(m)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
V = {'side': ((2.4, -0.05, 0.55), (0, -0.05, 0.5), 60), 'sideL': ((-2.4, -0.05, 0.55), (0, -0.05, 0.5), 60),
     'q34': ((1.5, -1.8, 0.95), (0, -0.05, 0.5), 55), 'front': ((0, -2.6, 0.7), (0, 0, 0.5), 55), 'chase': ((0, 2.6, 1.3), (0, -0.2, 0.5), 50),
     'top': ((0.01, -0.05, 3.0), (0, -0.05, 0.5), 45)}
for spec in shots.split(','):
    clip, fr = spec.split(':'); rd_pose.set_action(sc, clip); sc.frame_set(int(fr))
    arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
    bw = lambda b: arm.matrix_world @ arm.pose.bones['mixamorig:' + b].head
    # close-ups aimed at the contacts: seat (side, right), hands on the grips (front 3/4 above), feet on the pedals (side)
    CU = {'cu_seat': (bw('Hips') + Vector((0, 0, -0.08)), Vector((0.75, -0.05, 0.12)), 50),
          'cu_seatL': (bw('Hips') + Vector((0, 0, -0.08)), Vector((-0.75, -0.05, 0.12)), 50),
          'cu_hands': ((bw('LeftHand') + bw('RightHand')) * 0.5, Vector((0.45, -0.75, 0.35)), 45),
          'cu_handR': (bw('RightHand'), Vector((0.45, -0.25, 0.25)), 50),
          'cu_feet': ((bw('LeftToeBase') + bw('RightToeBase')) * 0.5, Vector((0.8, -0.1, 0.15)), 45)}
    for v in views:
        if v in CU:
            tgt, off, lens = CU[v]; V[v] = (tuple(tgt + off), tuple(tgt), lens)
        loc, tgt, lens = V[v]
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        sc.render.resolution_x = res; sc.render.resolution_y = res
        sc.render.filepath = f'{pre}_{clip}{fr}_{v}.png'; bpy.ops.render.render(write_still=True)
print('LOOK_DONE')
