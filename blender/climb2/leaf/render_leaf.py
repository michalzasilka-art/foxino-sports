# render_leaf.py - review renders of the climb greenery kits on a world's rock (EEVEE, 4 threads, <= 1024 px)
#   blender -b --factory-startup --threads 4 -P render_leaf.py -- --dir <folder> --glob 'climb2-leaf-*.glb' --out sheet.jpg --mode sheet|mock
#        [--rock '#cfd0cb'] [--light nature|canyon|snow] [--snow] [--skip desert]
# --snow: a snow layer on the ledge top (world 3). --skip: leave out files whose name holds this word.
# sheet: every piece on a sculpted wall with a ledge, seen with the game camera's lens (60 deg vertical) from a little below and to the side, ~8 m out.
# mock:  a dense wall, 9:16, the camera at about the game's distance (5.5 m, 1.5 m to the side, 1.2 m below where it looks), grey stand-in holds.
# Light like C3's v176 canyon look: the rock one light sandstone (#f7dcc0), a low warm sun raking from the side, a cool blue sky fill.
import bpy, sys, os, math, glob, random
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
MODE = arg('--mode', 'sheet')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for f in sorted(glob.glob(os.path.join(arg('--dir'), arg('--glob', 'climb2-leaf-*.glb')))):
    if arg('--skip') and arg('--skip') in os.path.basename(f):
        continue
    bpy.ops.import_scene.gltf(filepath=f)
P = {o.name: o for o in sc.objects if o.type == 'MESH' and o.parent is None}
for o in P.values():                                   # three.js draws COLOR_0 as the colour: the same here
    for m in o.data.materials:
        if m.get('vc'):
            continue
        m['vc'] = 1; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = o.data.color_attributes[0].name; nt.links.new(va.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
    o.hide_render = True


def lin(h):
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(name, hexc, rough=0.95):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(hexc), 1); b.inputs['Roughness'].default_value = rough; return m


ROCK, HOLD, SNOWM = mat('Rock', arg('--rock', '#f7dcc0')), mat('Hold', '#a9afb5', 0.8), mat('Snow', '#f2f6fb', 0.7)
LIGHT = arg('--light', 'canyon')


def wall(x0, x1, z0, z1):
    """a sculpted sandstone wall facing -Y (soft bumps), the plane y = 0 its mean"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=int((x1 - x0) * 8), y_subdivisions=int((z1 - z0) * 8), size=1)
    w = bpy.context.object; w.scale = (x1 - x0, z1 - z0, 1); w.rotation_euler = (math.radians(90), 0, 0); w.location = ((x0 + x1) / 2, 0.05, (z0 + z1) / 2)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    tx = bpy.data.textures.new('bump', 'CLOUDS'); tx.noise_scale = 0.9; tx.noise_depth = 2
    dm = w.modifiers.new('d', 'DISPLACE'); dm.texture = tx; dm.strength = 0.16; dm.mid_level = 0.5; dm.direction = 'NORMAL'
    for p in w.data.polygons:
        p.use_smooth = True
    w.data.materials.append(ROCK); return w


def ledge(x0, x1, ztop, depth=0.75, h=0.35):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, -depth / 2 + 0.05, ztop - h / 2)); o = bpy.context.object; o.scale = (x1 - x0, depth + 0.1, h)
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.08; bv.segments = 3; o.data.materials.append(ROCK)
    for p in o.data.polygons:
        p.use_smooth = True
    if '--snow' in argv:                                                    # world 3: a soft snow layer on the ledge top, over its lip
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, -depth / 2 + 0.03, ztop + 0.03)); sn = bpy.context.object; sn.scale = (x1 - x0, depth + 0.06, 0.1)
        bv = sn.modifiers.new('b', 'BEVEL'); bv.width = 0.045; bv.segments = 4; sn.data.materials.append(SNOWM)
        for p in sn.data.polygons:
            p.use_smooth = True
    return o


def put(name, loc, s=1.0, flip=False, rz=0.0):
    src = P[name]; o = src.copy(); sc.collection.objects.link(o); o.hide_render = False
    o.location = loc; o.scale = (-s if flip else s, s, s); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, rz, 0); return o


def hold(x, z, r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(x, -0.02, z)); o = bpy.context.object
    o.scale = (r.uniform(0.09, 0.13), r.uniform(0.06, 0.09), r.uniform(0.06, 0.09)); o.rotation_euler = (r.uniform(-0.4, 0.4), r.uniform(-0.6, 0.6), r.uniform(0, 3)); o.data.materials.append(HOLD)


r = random.Random(7)
def kind(n):
    return 'hang' if any(k in n for k in ('Vine', 'Curtain', 'MossTuft', 'Creeper')) else 'drape' if any(k in n for k in ('Drape', 'GrassStrip')) else 'ground'


def xs(o):
    v = [p.co.x for p in o.data.vertices]; return min(v), max(v)


if MODE == 'sheet':
    hang = [n for n in sorted(P) if kind(n) == 'hang']; drape = [n for n in sorted(P) if kind(n) == 'drape']; ground = [n for n in sorted(P) if kind(n) == 'ground']
    hmax = max([-min(v.co.z for v in P[n].data.vertices) for n in hang] + [0]); gmax = max([max(v.co.z for v in P[n].data.vertices) for n in ground] + [0])
    dmax = max([-min(v.co.z for v in P[n].data.vertices) for n in drape] + [0])
    zs = dmax + 0.4; ztop = zs + gmax + 0.5 + hmax if hang else zs
    placed = []
    x = 0.0
    for n in hang:
        mn, mx = xs(P[n]); put(n, (x - mn, 0, ztop)); placed.append((x, x + mx - mn)); x += mx - mn + 0.4
    w1 = x; x = 0.0
    for n in ground:
        mn, mx = xs(P[n]); put(n, (x - mn, -0.35 if 'Litter' in n else 0.0, zs)); x += mx - mn + 0.35
    for n in drape:
        mn, mx = xs(P[n]); x += 0.2; put(n, (x - mn, -0.7, zs)); x += mx - mn + 0.3
    W = max(w1, x); z0, z1 = -0.3 if drape else zs - 0.6, ztop + 0.4 if hang else zs + gmax + 0.4
    wall(-1.5, W + 1.5, z0 - 1.2, z1 + 0.9); ledge(-1.0, W + 1.0, zs)
    asp = 16 / 9; th = math.tan(math.radians(30)); dist = max((z1 - z0) / 2 / th, W / 2 / (th * asp)) * 1.08 + 0.6
    look = Vector((W / 2, 0, (z0 + z1) / 2)); eye = look + Vector((1.5, -dist, -1.2)); res = (1024, 576)
else:
    wall(-4.5, 4.5, -0.5, 10.5); ledge(-4.5, 4.5, 3.6, depth=0.85)
    for lx in (-1.8, 0.0, 1.8):                                             # three hold ladders (the routes)
        for i in range(22):
            z = 0.3 + i * 0.45 + r.uniform(-0.06, 0.06)
            if 3.0 < z < 3.9:
                continue
            hold(lx + (0.18 if i % 2 else -0.18) + r.uniform(-0.04, 0.04), z, r)
    L = [  # (name, x, y, z, scale, flip)  - gaps between the ladders (+-0.9), beyond them (+-2.7), the ledge
        ('SM_Leaf_Curtain_2', -2.9, 0, 9.6, 1.0, False), ('SM_Leaf_Curtain_1', 2.8, 0, 9.4, 1.1, True), ('SM_Leaf_Vine_4m', -0.95, 0, 9.8, 1.0, False),
        ('SM_Leaf_Vine_3m', 0.9, 0, 8.4, 1.0, True), ('SM_Leaf_Creeper_2', 1.05, 0, 6.3, 0.9, False), ('SM_Leaf_MossTuft_3', -0.9, 0, 6.2, 0.9, False),
        ('SM_Leaf_MossTuft_2', 0.95, 0, 5.2, 1.0, True), ('SM_Leaf_TreeTop_2', -2.6, 0, 5.0, 1.0, False), ('SM_Leaf_Creeper_1', -0.9, 0, 4.9, 1.0, True),
        ('SM_Leaf_Drape_2', -0.9, -0.85, 3.6, 1.0, False), ('SM_Leaf_Drape_1', 0.95, -0.85, 3.6, 1.1, True), ('SM_Leaf_Drape_1', -2.7, -0.85, 3.6, 0.9, False),
        ('SM_Leaf_Drape_2', 2.75, -0.85, 3.6, 0.9, True),
        ('SM_Leaf_Fern_1', -2.6, 0, 3.6, 1.0, False), ('SM_Leaf_Bush_2', 2.7, 0, 3.6, 1.0, True), ('SM_Leaf_Bush_1', -0.9, -0.05, 3.6, 0.8, False),
        ('SM_Leaf_Fern_2', 0.95, -0.05, 3.6, 0.85, True), ('SM_Leaf_Litter_1', -1.7, -0.45, 3.6, 1.0, False), ('SM_Leaf_Litter_1', 1.9, -0.5, 3.6, 0.9, True),
        ('SM_Leaf_MossTuft_1', -0.85, 0, 2.6, 1.0, False), ('SM_Leaf_TreeTop_1', 2.6, 0, 1.0, 1.0, True), ('SM_Leaf_MossTuft_2', 0.9, 0, 1.9, 0.8, False),
        ('SM_Leaf_Flowers_2', -1.75, -0.2, 3.6, 1.0, False), ('SM_Leaf_Grass_2', 1.85, -0.12, 3.6, 1.0, True), ('SM_Leaf_GrassStrip_1', -1.75, -0.85, 3.6, 1.0, False),
        ('SM_Leaf_Flowers_1', 0.0, -0.1, -0.45, 1.0, False), ('SM_Leaf_Grass_1', 1.9, 0, -0.45, 1.0, False),
        ('SM_Leaf_Fern_1', -2.8, 0, -0.45, 1.1, True), ('SM_Leaf_Bush_2', 0.95, 0, -0.45, 0.9, False), ('SM_Leaf_Bush_1', -0.95, 0, -0.45, 1.0, True),
    ]
    for n, x_, y_, z_, s_, f_ in L:
        put(n, (x_, y_, z_), s_, f_)
    look, eye, res = Vector((0.3, 0, 5.3)), Vector((1.8, -6.2, 4.1)), (576, 1024)

cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.angle_y = math.radians(60); cam.location = eye
cam.rotation_euler = (look - eye).to_track_quat('-Z', 'Y').to_euler()
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(62), 0, math.radians(58)); sun.data.color = (1.0, 0.86, 0.68); sun.data.energy = 4.2; sun.data.angle = math.radians(4)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.6, 0.74, 0.95, 1); bg.inputs[1].default_value = 0.9
if LIGHT == 'nature':                                                       # world 1: bright fresh daylight, a higher neutral sun, a blue sky
    sun.rotation_euler = (math.radians(48), 0, math.radians(35)); sun.data.color = (1.0, 0.96, 0.9); sun.data.energy = 3.1; bg.inputs[0].default_value = (0.45, 0.65, 1.0, 1)
elif LIGHT == 'snow':                                                       # world 3: cool light, a pale grey-blue sky
    sun.rotation_euler = (math.radians(55), 0, math.radians(40)); sun.data.color = (0.92, 0.95, 1.0); sun.data.energy = 3.4; bg.inputs[0].default_value = (0.66, 0.74, 0.86, 1)
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
try:
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'
except TypeError:
    sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = arg('--out')
bpy.ops.render.render(write_still=True); print('RENDERED', arg('--out'))
