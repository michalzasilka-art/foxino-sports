# qa.py <glb> : blender-asset-qa on the darts venue (all meshes together); prints DVQA json
import bpy, sys, os, json
argv = sys.argv[sys.argv.index('--') + 1:]
sys.path.insert(0, os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'blender-asset-qa', 'scripts'))
import qa_check
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=argv[0])
ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']
tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in ms}
q = qa_check.run(objects=[o.name for o in ms], profile='game', eps=0.001, tol=0.004, uv=False)
print('DVQA ' + json.dumps({'tris': tris, 'total': sum(tris.values()), 'empties': sorted(o.name for o in bpy.context.scene.objects if o.type == 'EMPTY'), 'errors': q.get('errors', []), 'warnings': q.get('warnings', [])[:14]}))
