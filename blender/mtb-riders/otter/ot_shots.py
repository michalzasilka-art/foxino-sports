# ot_shots.py - preview renders of a decoded ride GLB (EEVEE, headless).
#   blender -b --factory-startup -P ot_shots.py -- <decoded.glb> <out_dir> <prefix> <spec>...
# spec = clip@time_s:view[:res]   view = side | sideL | front34 | back34 | chase | head | front | hands | top |
#        seat | seatL | feet | gripR | gripL (close-ups that follow a joint)
# e.g. stand@0:side pedal@0.4:side ready@1:front34 stand@0:head
import bpy, sys, os, math
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/c-wt/blender/mtb-ready')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mtb-ready'))
import rd_pose
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
glb, outd, pre = a[:3]; specs = a[3:]
os.makedirs(outd, exist_ok=True)
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=glb)
for o in sc.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.78, 0.84, 0.9, 1); bg.inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.rotation_euler = (0.75, 0.15, 0.6); sun.data.energy = 3.0
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
gp = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.5, 0.33, 1); gp.data.materials.append(m)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
VIEWS = {  # loc, target, lens
    'side': ((2.6, -0.05, 0.62), (0, -0.05, 0.55), 60),
    'sideL': ((-2.6, -0.05, 0.62), (0, -0.05, 0.55), 60),
    'front34': ((1.5, -1.9, 0.95), (0, -0.05, 0.55), 55),
    'back34': ((-1.4, 2.0, 1.1), (0, 0, 0.55), 55),
    'chase': ((0, 3.2, 1.6), (0, -0.2, 0.55), 50),
    'front': ((0, -2.8, 0.7), (0, 0, 0.55), 55),
    'head': ((0.35, -0.75, 1.05), (0, -0.05, 0.93), 70),
    'hands': ((0.55, -0.6, 1.1), (0, -0.22, 0.75), 50),
    'top': ((0.0, -0.1, 2.8), (0, -0.1, 0.5), 50),
    # close-ups that follow the bike: target = a body joint, camera offset from it
    'seat': (None, 'Hips', ((0.75, 0.05, 0.05), (0, 0.02, -0.06), 50)),
    'seatL': (None, 'Hips', ((-0.75, 0.05, 0.05), (0, 0.02, -0.06), 50)),
    'feet': (None, 'RightFoot', ((0.7, -0.25, 0.12), (-0.05, 0.0, -0.02), 50)),
    'gripR': (None, 'RightHand', ((0.35, -0.3, 0.2), (0.02, -0.02, -0.01), 50)),
    'gripL': (None, 'LeftHand', ((-0.35, -0.3, 0.2), (-0.02, -0.02, -0.01), 50)),
}
for sp in specs:
    parts = sp.split(':'); ct, view = parts[0], parts[1]; res = int(parts[2]) if len(parts) > 2 else 700
    clip, t = ct.split('@'); t = float(t)
    rd_pose.set_action(sc, clip); sc.frame_set(0)
    act = bpy.data.actions[clip]; f = act.frame_range[0] + t * 30
    sc.frame_set(int(f), subframe=f - int(f))
    loc, tg, lens = VIEWS[view]
    if loc is None:   # a close-up on a joint
        arm = sc.objects['Armature']; jp = arm.matrix_world @ arm.pose.bones['mixamorig:' + tg].head
        off, toff, lens = lens; tg = jp + Vector(toff); loc = tg + Vector(off)
    if view == 'head':   # follow the head
        arm = sc.objects['Armature']; hb = arm.pose.bones['mixamorig:Head']
        hp = arm.matrix_world @ hb.head; tg = hp + Vector((0, -0.02, 0.06)); loc = tg + Vector((0.35, -0.7, 0.12))
    cam.location = loc; cam.rotation_euler = (Vector(tg) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.resolution_x = res; sc.render.resolution_y = res
    sc.render.filepath = os.path.join(outd, f'{pre}_{clip}_{t:g}_{view}.png'); bpy.ops.render.render(write_still=True)
print('SHOTS_DONE')
