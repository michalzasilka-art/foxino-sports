# render_plants.py - review sheet of the plant kit on a rock wall (EEVEE, 4 threads), from the raw GLB
#   blender -b --factory-startup --threads 4 -P render_plants.py -- --glb climb2-plants.glb --out sheet.jpg [--size 1600]
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=arg('--glb'))
tops = sorted([o for o in sc.objects if o.parent is None and o.type == 'MESH'], key=lambda o: o.name)
for o in tops:                                 # three.js multiplies COLOR_0 in: do the same here
    for m in o.data.materials:
        if m.get('vc'):
            continue
        m['vc'] = 1; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        lk = next((l for l in nt.links if l.to_socket == b.inputs['Base Color']), None)
        if lk and o.data.color_attributes:
            va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = o.data.color_attributes[0].name
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
            nt.links.new(lk.from_socket, mx.inputs[6]); nt.links.new(va.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        elif o.data.color_attributes:                                          # low-poly kit: the colour is COLOR_0 alone
            va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = o.data.color_attributes[0].name; nt.links.new(va.outputs['Color'], b.inputs['Base Color'])
# lay the wall pieces out in rows on a rock wall; cards and the butterfly in front of it, lower right
wall = [o for o in tops if 'Card' not in o.name and 'Butterfly' not in o.name]
slots = {'Fern': 0, 'Bromeliad': 0, 'Moss': 1, 'Vine': 2, 'Liana': 2, 'Flower': 3, 'Leaf': 3, 'Monstera': 3, 'Palm': 3, 'Roots': 2, 'Prop': 1}
rows = {}
for o in wall:
    k = next(v for kk, v in slots.items() if kk in o.name); rows.setdefault(k, []).append(o)
zrow = {0: 9.0, 1: 6.6, 2: 5.6, 3: 1.6}
for k, obs in rows.items():
    x = 0.0
    for o in obs:
        w = o.dimensions.x; mn = min(v.co.x for v in o.data.vertices); o.location = (x - mn, 0, zrow[k]); x += w + 0.45
for i, o in enumerate([o for o in tops if 'Card' in o.name]):
    o.location = (9.2 + (i % 2) * 1.15, -1.0, 2.4 - (i // 2) * 1.15 + (1 if 'Card_2' in o.name else 0)); o.scale = (1, 1, 1)
for o in tops:
    if 'Butterfly' in o.name:
        o.location = (11.8, -0.6, 3.0); o.scale = (3, 3, 3)
rock = bpy.data.materials.new('Rock'); rock.use_nodes = True; rb = rock.node_tree.nodes['Principled BSDF']
rb.inputs['Base Color'].default_value = (0.32, 0.31, 0.29, 1); rb.inputs['Roughness'].default_value = 0.9
bpy.ops.mesh.primitive_plane_add(size=1, location=(6, 0.0, 5.5), rotation=(math.radians(90), 0, 0)); pl = bpy.context.object; pl.scale = (16, 13, 1); pl.data.materials.append(rock)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 13.4; cam.location = (6.2, -20, 5.4); cam.rotation_euler = (math.radians(90), 0, 0)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.2
sun.rotation_euler = (math.radians(55), math.radians(-25), math.radians(-30)); sun.data.color = (1.0, 0.95, 0.85)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.65, 0.75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
sz = int(arg('--size', '1600')); sc.render.resolution_x, sc.render.resolution_y = sz, int(sz * 0.62)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = arg('--out')
if '--lowpoly' in argv:                                                       # v173 low-poly review: warm rock, sky, neutral tone mapping (like three.js Neutral)
    rb.inputs['Base Color'].default_value = (0.26, 0.20, 0.14, 1)             # #8d7a66
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.69, 1.0, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    try:
        sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'
    except TypeError:
        sc.view_settings.view_transform = 'Standard'
if '--canyon' in argv:                                                        # v175 Sunlit Canyon review: orange sandstone, pale sky, low warm raking sun
    rb.inputs['Base Color'].default_value = (0.75, 0.25, 0.08, 1)             # #e08a4f
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.70, 0.90, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    sun.rotation_euler = (math.radians(70), math.radians(-45), math.radians(-40)); sun.data.color = (1.0, 0.86, 0.68); sun.data.energy = 3.6
    try:
        sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'
    except TypeError:
        sc.view_settings.view_transform = 'Standard'
if '--toon' in argv:                                                          # cartoon-with-outline review look (toon_look.py)
    import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import toon_look; toon_look.apply(sc)
bpy.ops.render.render(write_still=True); print('RENDERED', arg('--out'))
