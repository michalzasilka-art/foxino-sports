# prev.py: preview renders of a decoded ride GLB (EEVEE).
#   blender -b --factory-startup -P prev.py -- <decoded.glb> <out_dir> <prefix> [mode=sheet|views|all] [cols=5]
# sheet: all 20 clips at mid-time, side view, one contact sheet (<prefix>_sheet.png, 5 x 4 tiles with the clip name burnt
#        in as a thin bar is NOT added: the order is the file's clip order, listed in <prefix>_sheet.txt)
# views: side view in pedal and ready, a front 3/4, a 9:16 chase view and a head close-up.
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, OD, PRE = a[0], a[1], a[2]; MODE = a[3] if len(a) > 3 else 'all'; COLS = int(a[4]) if len(a) > 4 else 5
os.makedirs(OD, exist_ok=True)
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=GLB)
for o in sc.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
def setclip(name, f):
    act = bpy.data.actions[name]
    for o in sc.objects:
        ad = o.animation_data
        if not ad: continue
        sl = [s for s in act.slots if s.identifier == 'OB' + o.name]
        ad.action = act if sl else None
        if sl: ad.action_slot = sl[0]
    sc.frame_set(int(round(f))); bpy.context.view_layer.update()
sc.render.engine = 'BLENDER_EEVEE'
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('pw'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.80, 0.86, 0.92, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('psun', bpy.data.lights.new('psun', 'SUN')); sc.collection.objects.link(sun)
sun.rotation_euler = (0.7, 0.1, 0.9); sun.data.energy = 3.2
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0)); gp = bpy.context.object
m = bpy.data.materials.new('pg'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.45, 0.55, 0.36, 1)
gp.data.materials.append(m)
cam = bpy.data.objects.new('pcam', bpy.data.cameras.new('pcam')); sc.collection.objects.link(cam); sc.camera = cam
def look(loc, tgt, lens, rx, ry):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens; sc.render.resolution_x = rx; sc.render.resolution_y = ry
def shot(fn):
    sc.render.filepath = os.path.join(OD, fn); bpy.ops.render.render(write_still=True); return os.path.join(OD, fn)
clips = [x.name for x in bpy.data.actions]
order = ['stand', 'pedal', 'tuck', 'pump', 'takeoff', 'air', 'land', 'trick_tabletop', 'trick_nohander', 'trick_superman', 'trick_360',
         'trick_backflip', 'wobble', 'bush_land', 'cheer', 'idle_start', 'spot_left', 'spot_right', 'look_back', 'ready']
clips = [c for c in order if c in clips]
# Blender world: the rider faces -Y (glTF +Z), up +Z; side view from +X (rider's left)
H = 0.95
if MODE in ('sheet', 'all'):
    tiles = []
    for c in clips:
        act = bpy.data.actions[c]; f0, f1 = act.frame_range
        setclip(c, (f0 + f1) / 2)
        look((1.75, -0.08, 0.6), (0, -0.08, 0.52), 50, 360, 360)
        p = shot(f'_tile_{c}.png'); im = bpy.data.images.load(p); px = np.array(im.pixels[:]).reshape(360, 360, 4); tiles.append(px[::-1]); bpy.data.images.remove(im); os.remove(p)
    rows = math.ceil(len(tiles) / COLS); sheet = np.ones((rows * 360, COLS * 360, 4))
    for i, t in enumerate(tiles):
        r, c = divmod(i, COLS); sheet[r * 360:(r + 1) * 360, c * 360:(c + 1) * 360] = t
    img = bpy.data.images.new('sheet', COLS * 360, rows * 360, alpha=True)
    img.pixels = sheet[::-1].ravel(); img.filepath_raw = os.path.join(OD, f'{PRE}_sheet.png'); img.file_format = 'PNG'; img.save()
    open(os.path.join(OD, f'{PRE}_sheet.txt'), 'w').write('mid-time of each clip, left to right, top to bottom:\n' + '\n'.join(clips) + '\n')
if MODE in ('views', 'all'):
    for c in ('pedal', 'ready'):
        act = bpy.data.actions[c]; f0, f1 = act.frame_range
        setclip(c, (f0 + f1) / 2)
        look((2.3, -0.1, 0.58), (0, -0.1, 0.5), 50, 800, 800); shot(f'{PRE}_side_{c}.png')
    setclip('stand', 0)
    look((1.15, -1.45, 0.95), (0, -0.05, 0.52), 45, 800, 800); shot(f'{PRE}_front34.png')
    look((0, 3.2, 1.6), (0, -0.15, 0.5), 50, 540, 960); shot(f'{PRE}_chase_9x16.png')
    hb = [o for o in sc.objects if o.type == 'ARMATURE'][0]
    hp = hb.matrix_world @ hb.pose.bones['mixamorig:Head'].head
    look((hp.x + 0.30, hp.y - 0.42, hp.z + 0.12), (hp.x, hp.y, hp.z + 0.09), 50, 800, 800); shot(f'{PRE}_head.png')
if MODE in ('close', 'all'):
    # close-ups of the contacts in one clip (env PREV_CLIP, default pedal; PREV_F frame, default mid): seat from the left side,
    # left hand on its grip from the front-left above, left foot on its pedal from the left side; one 3-tile strip <prefix>_close_<clip>.png
    c = os.environ.get('PREV_CLIP', 'pedal'); act = bpy.data.actions[c]; f0, f1 = act.frame_range
    f = float(os.environ['PREV_F']) if os.environ.get('PREV_F') else (f0 + f1) / 2
    setclip(c, f)
    hb = [o for o in sc.objects if o.type == 'ARMATURE'][0]
    bp = lambda n: hb.matrix_world @ hb.pose.bones['mixamorig:' + n].head
    hips, hand, mid, foot, toe = bp('Hips'), bp('LeftHand'), bp('LeftHandMiddle1'), bp('LeftFoot'), bp('LeftToeBase')
    tiles = []; R_ = 600
    for k, (loc, tgt, lens) in enumerate((
            ((hips.x + 0.75, hips.y + 0.05, hips.z - 0.02), (hips.x, hips.y + 0.02, hips.z - 0.10), 50),
            ((hand.x + 0.22, hand.y - 0.30, hand.z + 0.24), ((hand + mid) / 2), 50),
            ((toe.x + 0.55, toe.y - 0.05, toe.z + 0.08), ((foot + toe) / 2 + Vector((0, 0, -0.04))), 50))):
        look(loc, tgt, lens, R_, R_)
        p = shot(f'_close_{k}.png'); im = bpy.data.images.load(p); px = np.array(im.pixels[:]).reshape(R_, R_, 4); tiles.append(px[::-1]); bpy.data.images.remove(im); os.remove(p)
    strip = np.concatenate(tiles, axis=1)
    img = bpy.data.images.new('close', 3 * R_, R_, alpha=True)
    img.pixels = strip[::-1].ravel(); img.filepath_raw = os.path.join(OD, f'{PRE}_close_{c}.png'); img.file_format = 'PNG'; img.save()
print('PREV_DONE')
