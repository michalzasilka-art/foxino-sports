# render_previews.py - preview sheets for the MTB bike (headless, EEVEE).
#   blender -b --factory-startup -P render_previews.py -- --out DIR --bikes mtb-bike.blend --tmp TMPDIR
#        [--new foxino=a.glb,rob=b.glb,...] [--old foxino=a.glb,...] [--size 512] [--clips pedal:0.25,stand:0.5,air:0.5] [--tag NAME]
# The ride GLBs given must be plain (decoded with glbio.mjs: Blender cannot read meshopt).
# Sheets written to DIR:
#   bike-views-<frame colour>.jpg : side, 3/4 front, 3/4 back, chase camera (behind and above) of the bike alone
#   rider-<rider>[-<tag>].jpg     : the rider on the new bike in the --clips clips (default pedal, stand, air), side + chase
#   old-vs-new.jpg                : every rider in the stand clip, old bike (left) and new bike (right)
import bpy, sys, os, math
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT, BIKES, TMP = arg('--out'), arg('--bikes'), arg('--tmp')
SIZE = int(arg('--size', '512'))
def pairs(s):
    return dict(x.split('=', 1) for x in s.split(',')) if s else {}
NEW, OLD = pairs(arg('--new')), pairs(arg('--old'))
CLIPS = [(c, float(t)) for c, t in (x.split(':') for x in arg('--clips', 'pedal:0.25,stand:0.5,air:0.5').split(','))]
TAG = arg('--tag')
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o)
try:
    sc.render.engine = 'BLENDER_EEVEE'
except TypeError:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = sc.render.resolution_y = SIZE
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.62, 0.70, 0.80, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
ground = None


def add_ground(z):
    global ground
    if ground:
        bpy.data.objects.remove(ground)
    me = bpy.data.meshes.new('G'); s = 40
    me.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new('Gm'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.6, 0.5, 1)
    me.materials.append(m); ground = bpy.data.objects.new('G', me); sc.collection.objects.link(ground)


def shoot(path, loc, target, lens=50, ortho=None):
    cam.location = Vector(loc); d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    if ortho:
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def sheet(paths, cols, out, labels_bg=None):
    imgs = []
    for p in paths:
        im = bpy.data.images.load(p); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4); imgs.append(a); bpy.data.images.remove(im)
    h, wd = imgs[0].shape[:2]; rows = (len(imgs) + cols - 1) // cols; pad = 6
    big = np.ones(((h + pad) * rows + pad, (wd + pad) * cols + pad, 4), dtype=np.float32)
    for i, a in enumerate(imgs):
        r, c = divmod(i, cols); y0 = pad + (rows - 1 - r) * (h + pad); x0 = pad + c * (wd + pad)
        big[y0:y0 + h, x0:x0 + wd] = a
    out_im = bpy.data.images.new('sheet', big.shape[1], big.shape[0], alpha=True)
    out_im.pixels[:] = big.ravel(); out_im.filepath_raw = out; out_im.file_format = 'JPEG'; out_im.save(quality=88)
    bpy.data.images.remove(out_im)
    for p in paths:
        os.remove(p)
    print('SHEET', out)


# ---------------------------------------------------------------- the bike alone (from the build .blend)
if BIKES:
    with bpy.data.libraries.load(BIKES, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith('Bike_')]
    for colour, rider in (('white', 'foxino'), ('orange', 'rob')):
        coll = next(c for c in dst.collections if c.name == 'Bike_' + rider)
        sc.collection.children.link(coll)
        add_ground(-0.2892)
        c = Vector((0, 0, 0.0)); shots = []
        shots.append(shoot(os.path.join(TMP, 'b0.png'), (1.75, 0.0, 0.05), c, 50))
        shots.append(shoot(os.path.join(TMP, 'b1.png'), (1.15, 1.3, 0.5), c, 50))
        shots.append(shoot(os.path.join(TMP, 'b2.png'), (1.0, -1.35, 0.6), c, 50))
        shots.append(shoot(os.path.join(TMP, 'b3.png'), (0.2, -2.3, 1.2), c + Vector((0, 0.05, 0)), 60))
        sheet(shots, 2, os.path.join(OUT, 'bike-views-%s.jpg' % colour))
        sc.collection.children.unlink(coll)


# ---------------------------------------------------------------- riders (plain GLBs)
def import_ride(path):
    before = set(bpy.data.objects); acts0 = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    acts = {a.name: a for a in bpy.data.actions if a not in acts0}
    for o in new:
        if o.name.startswith('Icosphere'):
            o.hide_render = True
    return new, acts


def pose(objs, acts, clip, t=0.5):
    base = {a.split('.')[0]: a for a in acts}
    act = acts[base[clip]] if clip in base else None
    f0, f1 = act.frame_range
    for o in objs:
        ad = o.animation_data
        if not ad:
            continue
        for tr in ad.nla_tracks:
            tr.mute = True
        ad.action = act
        slot = next((s for s in act.slots if s.identifier == 'OB' + o.name.split('.')[0] or s.name_display == o.name), None)
        if slot is None:
            slot = next((s for s in act.slots if s.name_display.split('.')[0] == o.name.split('.')[0]), None)
        if slot:
            ad.action_slot = slot
        else:
            ad.action = None
    sc.frame_set(int(round(f0 + (f1 - f0) * t)))


def remove(objs):
    for o in objs:
        bpy.data.objects.remove(o)


def bounds(objs):
    pts = [o.matrix_world @ Vector(b) for o in objs if o.type == 'MESH' and not o.hide_render for b in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


for rider, path in NEW.items():
    objs, acts = import_ride(path); shots = []
    for clip, t in CLIPS:
        pose(objs, acts, clip, t)
        lo, hi = bounds(objs); c = (lo + hi) / 2; add_ground(0.0)
        shots.append(shoot(os.path.join(TMP, 'r_%s_side.png' % clip), (c.x - 2.0, c.y - 0.2, c.z + 0.2), c, 55))
        shots.append(shoot(os.path.join(TMP, 'r_%s_chase.png' % clip), (c.x + 0.3, c.y + 2.6, c.z + 1.3), c, 50))
    sheet(shots, 2, os.path.join(OUT, 'rider-%s%s.jpg' % (rider, '-' + TAG if TAG else '')))
    remove(objs)

if OLD:
    shots = []
    for rider in OLD:
        for path in (OLD[rider], NEW.get(rider)):
            if not path:
                continue
            objs, acts = import_ride(path); pose(objs, acts, 'stand', 0.5)
            lo, hi = bounds(objs); c = (lo + hi) / 2; add_ground(0.0)
            shots.append(shoot(os.path.join(TMP, 'ov_%s_%d.png' % (rider, len(shots))), (c.x - 2.2, c.y - 1.0, c.z + 0.55), c, 55))
            remove(objs)
    sheet(shots, 2, os.path.join(OUT, 'old-vs-new.jpg'))
