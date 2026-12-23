# blender -b --factory-startup --threads 4 -P sd_qa.py -- <folder of the raw GLBs> [diner,food,alive]: the checks of the blender-asset-qa skill for every piece and both distances (points that lie on each other welded first, as the skill's topology checks need it; no UV check: no textures)
import bpy, bmesh, sys, os, json
sys.path.insert(0, os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'blender-asset-qa', 'scripts')); import qa_check
a = sys.argv[sys.argv.index('--') + 1:]; bad = 0
for f in (a[1] if len(a) > 1 else 'diner,food,alive').split(','):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(a[0], f + '-raw.glb'))
    for top in sorted([o for o in bpy.data.objects if not o.parent], key=lambda o: o.name):
        L = [o for o in [top, *top.children_recursive] if o.type == 'MESH']
        for o in L:
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(o.data); bm.free()
        size = max(max(o.dimensions) for o in L); eps = 0.002 if size > 1.2 else 0.0008; r = qa_check.run(objects=[o.name for o in L], profile='game', eps=eps, tol=0.004 if size > 1.2 else 0.002, uv=False)
        w = [x for x in r['warnings'] if 'boundary' not in x and 'lowest point' not in x and 'enclosed' not in x]; bad += len(r['errors'])
        if r['errors'] or w: print('QA', f, top.name, '| ERR', *r['errors'], '| WARN', *[x[:150] for x in w], sep='  ')
    print('QA', f, 'done')
print('QA ERRORS', bad)
