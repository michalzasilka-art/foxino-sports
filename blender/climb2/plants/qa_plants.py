# qa_plants.py - blender-asset-qa on every piece of the plant kit, as delivered (the GLB imported), each piece on its own.
#   blender -b --factory-startup -P qa_plants.py -- --glb <climb2-plants.glb> --skills <~/.claude/skills> --out qa.json
import bpy, sys, os, json, importlib.util
argv = sys.argv[sys.argv.index('--') + 1:]
arg = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
GLB, skills, out = arg('--glb'), arg('--skills'), arg('--out')
sys.path.insert(0, os.path.join(skills, 'blender-asset-qa', 'scripts'))
spec = importlib.util.spec_from_file_location('qa_check', os.path.join(skills, 'blender-asset-qa', 'scripts', 'qa_check.py'))
qa = importlib.util.module_from_spec(spec); spec.loader.exec_module(qa)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
groups = {o.name: [o] + [c for c in o.children_recursive if c.type == 'MESH'] for o in bpy.data.objects if o.parent is None and o.type == 'MESH'}
res = {}
for g, obs in groups.items():
    names = []
    for o in obs:                                    # world-space copies, so child offsets count
        c = bpy.data.objects.new('QA_' + o.name, o.data.copy()); sc.collection.objects.link(c); c.data.transform(o.matrix_world); names.append(c.name)
    r = qa.run(objects=names, profile='game', uv=False)
    r['tris'] = sum(len(p.vertices) - 2 for n in names for p in bpy.data.objects[n].data.polygons)
    res[g] = r
    for n in names:
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
open(out, 'w').write(json.dumps(res, default=str, indent=1))
bad = {g: [r.get('errors'), [w for w in r.get('warnings', []) if 'duplicate verts' not in w]] for g, r in res.items() if r.get('errors') or [w for w in r.get('warnings', []) if 'duplicate verts' not in w]}
print('QA_PLANTS ' + json.dumps({'pass': [g for g, r in res.items() if r.get('pass')], 'issues': bad}, default=str))
