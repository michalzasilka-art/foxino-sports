# mkmix2.py out.blend : bake face-key states into separate meshes for asset-qa (rest pose)
import bpy, sys
out = sys.argv[-1]; b = bpy.data.objects['Body']; arm = bpy.data.objects['Foxino']; arm.animation_data.action = None
ST = {'S_rest': {'MouthClosed': 1, 'EyesClosed': 0.15}, 'S_blink': {'MouthClosed': 1, 'EyesClosed': 1}, 'S_half': {'MouthClosed': 1, 'EyesClosed': 0.5},
      'S_smile_shut': {'MouthClosed': 1, 'MouthSmile': 1, 'EyesClosed': 1}, 'S_smile_rest': {'MouthClosed': 1, 'MouthSmile': 1, 'EyesClosed': 0.15},
      'S_cheer': {'EyesClosed': 0.15}, 'S_mouth_half': {'MouthClosed': 0.5, 'EyesClosed': 0.15}, 'S_winkL': {'MouthClosed': 1, 'EyeClosedL': 1}, 'S_winkR': {'MouthClosed': 1, 'EyeClosedR': 1}}
for nm, vals in ST.items():
    for kb in b.data.shape_keys.key_blocks[1:]: kb.value = vals.get(kb.name, 0)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(b.evaluated_get(dg))
    o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o)
for kb in b.data.shape_keys.key_blocks[1:]: kb.value = 0
b.hide_set(True); b.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=out)
