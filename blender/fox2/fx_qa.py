"""blender -b --factory-startup -P fx_qa.py -- <raw folder> <name> ..: the skill blender-asset-qa on the finished files + open edges, thin triangles, weights"""
import bpy, sys, json, numpy as np
sys.path.insert(0, 'C:/Users/micha/.claude/skills/blender-asset-qa/scripts'); import qa_check
D, *names = sys.argv[sys.argv.index('--') + 1:]
for n in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{D}/{n}.glb', merge_vertices=True); obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature()]
    r = qa_check.run(objects=[o.name for o in obs], profile='game'); print('@@', n, [(o.name, len(o.data.polygons), tuple(round(v, 3) for v in o.dimensions)) for o in obs]); print('@@', json.dumps(r, default=str)[:int(6000 / len(names))])
