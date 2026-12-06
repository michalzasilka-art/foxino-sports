# qa_bike.py - blender-asset-qa on one rider's bike in mtb-bike.blend, the way it is exported.
#   blender -b mtb-bike.blend -P qa_bike.py -- --rider foxino --skills <~/.claude/skills> [--out qa.json]
# - the bike's objects carry the ride file's node TRS (pegs: scale 1.52); the transforms are applied on copies first, so
#   qa_check reads world-space geometry with unit scale (nothing is saved);
# - the bike is vertex-coloured with no picture, so the UV check is off (--no-uv);
# - z-fight pairs are also listed with their positions, so they can be found.
import bpy, sys, os, json, importlib.util
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
rider = argv[argv.index('--rider') + 1]
skills = argv[argv.index('--skills') + 1]
out = argv[argv.index('--out') + 1] if '--out' in argv else None
sys.path.insert(0, os.path.join(skills, 'blender-asset-qa', 'scripts'))
spec = importlib.util.spec_from_file_location('qa_check', os.path.join(skills, 'blender-asset-qa', 'scripts', 'qa_check.py'))
qa = importlib.util.module_from_spec(spec); spec.loader.exec_module(qa)

src = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.' + rider)]
sc = bpy.context.scene
names = []
for o in src:
    c = bpy.data.objects.new('QA_' + o.name.split('.')[0], o.data.copy())
    c.matrix_world = o.matrix_world.copy()
    sc.collection.objects.link(c)
    c.data.transform(c.matrix_world); c.matrix_world = c.matrix_world.__class__.Identity(4)
    names.append(c.name)
for o in src:
    o.hide_set(True)
res = qa.run(objects=names, profile='game', uv=False)

# where are the z-fight pairs: same test as qa_check (parallel within 1 mm, same facing, overlapping)
verts, tris, meta = [], [], []
for nm in names:
    ob = bpy.data.objects[nm]; me = ob.data; me.calc_loop_triangles(); base = len(verts)
    verts += [v.co.copy() for v in me.vertices]
    for t in me.loop_triangles:
        tris.append(tuple(base + i for i in t.vertices)); meta.append((nm, t.normal.copy()))
bvh = BVHTree.FromPolygons(verts, tris, epsilon=0.0); sets = [set(t) for t in tris]; pairs = {}
for ti, t in enumerate(tris):
    a, b, c = (verts[i] for i in t); n = meta[ti][1]; cen = (a + b + c) / 3
    for p in (cen, cen.lerp(a, .6), cen.lerp(b, .6), cen.lerp(c, .6)):
        for _, _, tj, _ in bvh.find_nearest_range(p, 0.001):
            if tj is None or tj == ti or sets[ti] & sets[tj]:
                continue
            n2 = meta[tj][1]
            if n.dot(n2) < 0.999:
                continue
            a2, b2, c2 = (verts[i] for i in tris[tj]); q = p - n2 * n2.dot(p - a2)
            if qa._point_in_tri(q, a2, b2, c2, n2):
                k = (min(ti, tj), max(ti, tj))
                pairs[k] = (meta[ti][0], meta[tj][0], [round(x, 4) for x in cen], [round(x, 3) for x in n])
res['zfight_where'] = list(pairs.values())[:40]
res['tris'] = {nm: sum(len(p.vertices) - 2 for p in bpy.data.objects[nm].data.polygons) for nm in names}
res['tris_total'] = sum(res['tris'].values())
txt = json.dumps(res, default=str)
if out:
    open(out, 'w').write(txt)
print('QA_JSON ' + txt)
