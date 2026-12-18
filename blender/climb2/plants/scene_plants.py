# scene_plants.py - the plant kit in context: a jungle rock wall dressed with the kit, seen from a 9:16 climbing camera
#   blender -b --factory-startup --threads 4 -P scene_plants.py -- --glb climb2-plants.glb --out scene.jpg
# Placement here is only for the review picture; in the game climb.js places the pieces.
import bpy, sys, math, random
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index('--') + 1:]
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=arg('--glb'))
src = {o.name: o for o in sc.objects if o.parent is None and o.type == 'MESH'}
for o in src.values():
    o.hide_render = True; o.hide_viewport = True
    for m in o.data.materials:                                       # multiply COLOR_0 in, as three.js does
        if m.get('vc') or not o.data.color_attributes:
            continue
        m['vc'] = 1; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
        va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = o.data.color_attributes[0].name
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        nt.links.new(lk.from_socket, mx.inputs[6]); nt.links.new(va.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
R = random.Random(4)

def place(name, x, z, s=1.0, rz=0.0, sx=None, y=0.0):
    o = bpy.data.objects.new(name + '.i', src[name].data); sc.collection.objects.link(o)
    o.rotation_mode = 'XYZ'; o.rotation_euler = (0, math.radians(rz), 0)              # the importer already made the mesh data Z-up; spin in the wall plane
    o.scale = (s * (sx if sx else 1), s, s); o.location = (x, y, z); return o

# the wall: a flat plane (attach points sit on y = 0) with a rock shader and bump
rock = bpy.data.materials.new('Rock'); rock.use_nodes = True; nt = rock.node_tree; b = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 9.0; n1.inputs['Detail'].default_value = 8
vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 7.0
nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
cr.elements[0].color = (0.07, 0.09, 0.06, 1); cr.elements[1].color = (0.30, 0.31, 0.25, 1)
nt.links.new(n1.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
mxv = nt.nodes.new('ShaderNodeMath'); mxv.operation = 'ADD'; nt.links.new(n1.outputs['Fac'], mxv.inputs[0]); nt.links.new(vo.outputs['Distance'], mxv.inputs[1])
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.25
nt.links.new(mxv.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); b.inputs['Roughness'].default_value = 0.95
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 6), rotation=(math.radians(90), 0, 0)); w = bpy.context.object; w.scale = (14, 18, 1); w.data.materials.append(rock)

# dress the wall; the hold ladder runs up x = 0 and stays clear
holdmat = bpy.data.materials.new('Hold'); holdmat.diffuse_color = (0.95, 0.55, 0.15, 1); holdmat.use_nodes = True
holdmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.95, 0.55, 0.15, 1)
for i in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=((-0.35 if i % 2 else 0.35), -0.02, 1.4 + i * 1.05), segments=12, ring_count=6)
    h = bpy.context.object; h.scale = (1.2, 0.6, 0.8); h.data.materials.append(holdmat)
# dense scatter on a jittered grid, the hold ladder (|x| < 0.75) kept clear
spots = []
for gx in range(-7, 8):
    for gz in range(0, 12):
        x, z = gx * 0.72 + R.uniform(-0.25, 0.25), 0.5 + gz * 0.95 + R.uniform(-0.3, 0.3)
        if abs(x) > 0.85:
            spots.append((x, z))
R.shuffle(spots); tris_in = 0; view = 0
def tri(n):
    return sum(len(p.vertices) - 2 for p in src[n].data.polygons)
for i, (x, z) in enumerate(spots):
    k = i % 10
    if k in (0, 1, 2, 3, 4):
        n = ('SM_Plant_Moss_4', 'SM_Plant_Moss_3', 'SM_Plant_Moss_2', 'SM_Plant_Moss_3', 'SM_Plant_Moss_2')[k]
        place(n, x, z, R.uniform(0.85, 1.15), R.uniform(-20, 20)); tris_in += tri(n)
        n2 = R.choice(('SM_Plant_Fern_1', 'SM_Plant_Fern_2', 'SM_Plant_Fern_3', 'SM_Plant_Bromeliad_1', 'SM_Plant_Bromeliad_1', 'SM_Plant_FlowerOrange_1', 'SM_Plant_FlowerBlue_1'))
        place(n2, x + R.uniform(-0.2, 0.2), z + R.uniform(0.0, 0.25), R.uniform(0.8, 1.1), R.uniform(-15, 15), sx=R.choice((1, -1)), y=-0.08); tris_in += tri(n2)
    elif k == 5:
        n = R.choice(('SM_Plant_Fern_1', 'SM_Plant_Fern_2', 'SM_Plant_Leaf_1', 'SM_Plant_Monstera_1')); place(n, x, z, R.uniform(0.8, 1.15), R.uniform(-15, 15), sx=R.choice((1, -1))); tris_in += tri(n)
    elif k == 9:
        n = R.choice(('SM_Plant_FlowerOrange_1', 'SM_Plant_FlowerBlue_1')); place(n, x, z, 1.0, R.uniform(-15, 15)); tris_in += tri(n)
        place('SM_Plant_Moss_1', x + 0.15, z - 0.15, 1.0); tris_in += tri('SM_Plant_Moss_1')
    elif k == 6:
        n = R.choice(('SM_Plant_Vine_2', 'SM_Plant_Vine_3')); place(n, x, z + 1.0); tris_in += tri(n)
    elif k == 7:
        place('SM_Plant_Moss_1', x, z, R.uniform(0.9, 1.3)); tris_in += tri('SM_Plant_Moss_1')
    elif k == 8 and z < 3:
        place('SM_Plant_Palm_1', x, z, 0.9, sx=R.choice((1, -1))); tris_in += tri('SM_Plant_Palm_1')
    elif k == 3 and False:
        place('SM_Plant_Roots_1', x, z + 1.2, 1.0, sx=R.choice((1, -1))); tris_in += tri('SM_Plant_Roots_1')
for o in sc.objects:
    if o.type == 'MESH' and '.i' in o.name and abs(o.location.x) < 3.2 and 0 < o.location.z < 9.5:
        view += sum(len(p.vertices) - 2 for p in o.data.polygons)
for i, x in enumerate((-1.35, 1.3)):                                          # big leaves at the wall foot, in frame
    n = ('SM_Plant_Monstera_1', 'SM_Plant_Leaf_1')[i]; place(n, x, 1.55, 0.9, sx=(1 if x > 0 else -1), y=-0.05); tris_in += tri(n)
print('SCENE_TRIS', tris_in, 'in view about', view)
place('SM_Plant_Liana_1', -4.2, 8.6, 1.0); bf = place('SM_Plant_Butterfly_1', 0.9, 4.2, 2.2, 25, y=-0.35)

# 9:16 camera looking up the wall a little, like the climb camera behind the climber
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -5.2, 2.4); cam.rotation_euler = (math.radians(102), 0, 0); cam.data.lens = 30; cam.data.clip_start = 0.05
# soft foreground cards in two corners, 1.2 m in front of the lens
d = 1.2; hh = d * 18 / 30; hw = hh * 9 / 16
def corner(name, sx, sz, s):
    o = bpy.data.objects.new(name + '.fg', src[name].data); sc.collection.objects.link(o); o.parent = cam
    o.rotation_mode = 'XYZ'; o.rotation_euler = (math.radians(-90), 0, 0); o.scale = (s * sx, s, s)   # card +Z (glTF) -> toward the lens
    o.location = (sx * -hw if sx > 0 else hw, sz * hh, -d)        # camera space: -Z forward, X right, Y up
    return o
corner('SM_Plant_Card_1', 1, -1, 0.45)          # bottom-left, origin bottom-left
corner('SM_Plant_Card_2', -1, 1, 0.42)          # top-right, mirrored, origin top-left

sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.4
sun.rotation_euler = (math.radians(62), math.radians(-12), math.radians(-22)); sun.data.color = (1.0, 0.94, 0.82)
w_ = bpy.data.worlds.new('W'); sc.world = w_; w_.use_nodes = True; bg = w_.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.55, 0.72, 0.85, 1); bg.inputs[1].default_value = 1.0
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
sc.render.resolution_x, sc.render.resolution_y = 576, 1024
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = arg('--out')
if '--toon' in argv:                                                          # cartoon-with-outline review look (toon_look.py)
    rb_ = rock.node_tree.nodes['Principled BSDF'].inputs['Base Color']                # flat cartoon rock for the review
    for l_ in list(rb_.links):
        rock.node_tree.links.remove(l_)
    rb_.default_value = (0.25, 0.16, 0.11, 1)
    import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import toon_look; toon_look.apply(sc)
bpy.ops.render.render(write_still=True); print('RENDERED', arg('--out'))
