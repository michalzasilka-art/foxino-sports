"""The Bips beside Foxino and Rob in the size of the game:  blender -b --factory-startup -P bip_size.py -- <out.png> <fox.glb> <rob.glb> <spec> [<spec> …]      fox.glb, rob.glb = the models of the game, unpacked with blender/mtb-ready/decode.mjs.  spec as in bip_see.py"""
import bpy, sys, os, runpy; a = sys.argv[sys.argv.index('--') + 1:]; here = os.path.dirname(os.path.abspath(__file__)); face = os.path.join(here, '..', '..', 'sports', 'models', 'fox2', 'face.webp')
import math; from mathutils import Vector
out, fox, rob, specs = a[0], a[1], a[2], a[3:]; os.environ['NORENDER'] = '1'; os.environ['STEP'] = '.50'; os.environ['ORDER'] = 'pair'; sys.argv = sys.argv[:sys.argv.index('--') + 1] + [out, 'front'] + specs; runpy.run_path(os.path.join(here, 'bip_see.py')); S = bpy.context.scene
PARTS = ['fur', 'shirt', 'trim', 'shorts', 'socks', 'boots', 'stripe', 'bstripe', 'band', 'button', 'tongue', 'lining', 'slining', 'toe', 'sole', 'accent', 'stud', 'lace', 'shoein', 'strap', 'dial', 'ring']
KIT = dict(shirt='7436da', trim='fbf8ff', shorts='f8f5fe', socks='fbf8ff', boots='7a33da', stripe='7436da', ring='7436da', band='fbf8ff', bstripe='7436da', button='fbf8ff', tongue='6b2cc2', lining='6430bc', slining='d8d5de', toe='fbf5ee', accent='fbf5ee', sole='fbf5ee', stud='fbf5ee', lace='fffbf2', shoein='532296', strap='2cc09a', dial='1d1b30', fur='ffffff')
def dress(o):          # Foxino's colours are a light value and the number of a part (sports/models/fox2/fox2.js, setKit)
    import numpy as np; at = o.data.color_attributes[0]; n = len(at.data); a = np.empty(n * 4, 'f'); at.data.foreach_get('color', a); a = a.reshape(n, 4); s = np.minimum(1, a[:, 0] * 1.18); p = np.round(a[:, 1] * 255 / 8).astype(int); L = np.array([[(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(KIT[q][i:i + 2], 16) / 255 for i in (0, 2, 4))] for q in PARTS]); c = L[np.clip(p, 0, len(PARTS) - 1)]; a[:, 0], a[:, 1], a[:, 2] = c[:, 0] * (.42 + .58 * s), c[:, 1] * (.30 + .70 * s), c[:, 2] * (.62 + .38 * s); at.data.foreach_set('color', a.ravel())
def bring(path, tall, x, yaw, keep):
    was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in was]; root = bpy.data.objects.new('root', None); S.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
        if o.type == 'MESH' and not keep(o): o.hide_render = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hs = []
    for o in new:
        if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg); m = e.to_mesh(); hs += [(e.matrix_world @ v.co).z for v in m.vertices]; e.to_mesh_clear()
    k = tall / (max(hs) - min(hs)); root.scale = (k, k, k); root.rotation_euler = (0, 0, math.radians(yaw)); root.location = (x, .42, -min(hs) * k)
    for o in new:
        if o.type != 'MESH' or o.hide_render: continue
        if o.name == 'Foxino': dress(o)
        for m in o.data.materials:
            if m.get('done'): continue
            m['done'] = 1; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = o.data.color_attributes[0].name; so = c.outputs[0]
            if m.name.startswith('M_Fur'): i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(face); x_ = t.nodes.new('ShaderNodeMix'); x_.data_type = 'RGBA'; x_.blend_type = 'MULTIPLY'; x_.inputs[0].default_value = 1; t.links.new(so, x_.inputs[6]); t.links.new(i.outputs[0], x_.inputs[7]); so = x_.outputs[2]
            t.links.new(so, b.inputs['Base Color'])
            if 'Glow' in m.name: t.links.new(so, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    print(os.path.basename(path), 'scale', round(k, 4), [o.name for o in new if o.type == 'MESH'])
first = lambda o: not any(t in o.name + (o.parent.name if o.parent else '') for t in ('LOD1', 'LOD2', 'Ico', 'blink', 'focus', 'laugh', 'sad', 'surprise', 'Heart', 'Hatch', 'Screen')); bring(fox, 1.55, -.62, 14, lambda o: 'Ico' not in o.name); bring(rob, 1.60 * 1.0, .62, -14, first)
co = S.camera; el = math.radians(9); D = Vector((0, -math.cos(el), math.sin(el))); W, H = 1500, 1000; S.render.resolution_x, S.render.resolution_y = W, H; co.location = Vector((0, 0, .72)) + D * 2.75 * 85 / 36; co.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('SAVED', out)
