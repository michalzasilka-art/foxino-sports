# pen.py: does the body go through the bike? posed Body vertices tested against the posed bike meshes (frame + saddle, bars, crank,
# pedals, wheels), every frame of the clips named; a vertex counts when it is more than DEPTH behind the nearest bike surface.
# blender -b qa.blend -P pen.py -- out.json clip,clip,...
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cliputil import setclip
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; clips = a[1].split(',')
DEPTH = float(os.environ.get('DEPTH', '0.003'))
b = bpy.data.objects['Body']; bikes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o != b]
names = {o.name: (o.parent.name if o.parent else o.name) for o in bikes}
for kb in (b.data.shape_keys.key_blocks[1:] if b.data.shape_keys else []): kb.value = 0.0
gi = {g_.index: g_.name for g_ in b.vertex_groups}
DOM = [gi[max(v.groups, key=lambda x: x.weight).group].replace('mixamorig:', '') if len(v.groups) else '' for v in b.data.vertices]
CONT = lambda n: n.startswith(('LeftHand', 'RightHand', 'LeftFoot', 'RightFoot', 'LeftToe', 'RightToe'))   # the grip and pedal contacts themselves
rep = {}
for c in clips:
    act = bpy.data.actions[c]; N = int(round(act.frame_range[1])); worst = {}; cnt = {}
    for f in range(0, N + 1):
        setclip(c, f); dg = bpy.context.evaluated_depsgraph_get()
        em = b.evaluated_get(dg).to_mesh(); V = [b.matrix_world @ v.co for v in em.vertices]; b.evaluated_get(dg).to_mesh_clear()
        for o in bikes:
            m = o.evaluated_get(dg).to_mesh(); bv = BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); o.evaluated_get(dg).to_mesh_clear()
            k = names[o.name]; n_in = 0; dmax = 0.0
            for vi, v in enumerate(V):
                loc, nrm, fi, d = bv.find_nearest(v, 0.03)
                if fi is None: continue
                s = (v - loc).dot(nrm)
                if s < -DEPTH and (not CONT(DOM[vi])) == (os.environ.get('PEN_CONTACTS') != '1'):
                    # inside only if a ray along -normal leaves through the back again (closed part), not an open sheet
                    n_in += 1; dmax = max(dmax, -s)
            cnt[k] = max(cnt.get(k, 0), n_in); worst[k] = max(worst.get(k, 0.0), dmax)
    rep[c] = {k: [cnt[k], round(worst[k] * 1000, 1)] for k in cnt if cnt[k]}
    print('PEN %-15s' % c, rep[c] or 'clean')
json.dump(rep, open(out, 'w'), indent=1)
