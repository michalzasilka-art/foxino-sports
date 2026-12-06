# s14_inside.py: body-in-bike check with ray parity on every 2nd frame of every clip (decoded shipped file).
#   blender -b --factory-startup -P s14_inside.py -- <decoded.glb> <out.json> [step=2]
# A bike vertex counts as inside the body when the nearest body face faces away from it, it is deeper than 3 mm and
# at least 2 of 3 rays from it cross the body surface an odd number of times. Each hit is put on the body part
# (largest skin weight) it is in. "grip" = hand / forearm around the bars, "sole" = foot / toe on a pedal: expected;
# everything else is listed as a problem.
import bpy, sys, os, json, math
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import rd_pose, rd_qa
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; glb, outp = a[0], a[1]; step = int(a[2]) if len(a) > 2 else 2
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
rd_pose.set_action(sc, 'stand'); sc.frame_set(0)
body = rd_qa.body_obj(sc); VG = {g.index: g.name.replace('mixamorig:', '') for g in body.vertex_groups}
dom = {}
for v in body.data.vertices:
    gs = sorted(v.groups, key=lambda g: -g.weight); dom[v.index] = VG[gs[0].group] if gs else '?'
parts = [(o.parent.name if o.parent else o.name, o) for o in rd_qa.bike_meshes(sc)]
DIRS = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
def check():
    dg = bpy.context.evaluated_depsgraph_get(); bvs, bps = rd_qa.world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    out = {}
    for name, o in parts:
        vs, _ = rd_qa.world_mesh(o, dg)
        for v in vs:
            loc, nor, idx, dist = tree.find_nearest(v, 0.1)
            if loc is None or (v - loc).dot(nor) >= 0 or dist <= 0.003: continue
            odd = 0
            for d in DIRS:
                o2 = v.copy(); hn = 0
                for _ in range(24):
                    h = tree.ray_cast(o2, d, 3.0)
                    if h[0] is None: break
                    hn += 1; o2 = h[0] + d * 1e-5
                odd += hn % 2
            if odd < 2: continue
            bp = dom[body.data.polygons[idx].vertices[0]]
            kind = 'grip' if name == 'fork_bars' and ('Hand' in bp or 'ForeArm' in bp) else 'sole' if name.startswith('pedal') and ('Foot' in bp or 'Toe' in bp) else 'problem'
            k = f'{kind}:{name}:{bp}'
            n, dm = out.get(k, (0, 0)); out[k] = (n + 1, max(dm, dist))
    return out
rep = {}
for act in bpy.data.actions:
    rd_pose.set_action(sc, act.name); f0, f1 = int(act.frame_range[0]), int(math.ceil(act.frame_range[1]))
    agg = {}
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        for k, (n, d) in check().items():
            pn, pd, pf = agg.get(k, (0, 0, f)); agg[k] = (max(pn, n), max(pd, d), f if d > pd else pf)
    rep[act.name] = {k: [v[0], round(v[1], 4), v[2]] for k, v in agg.items()}
    prob = {k: v for k, v in rep[act.name].items() if k.startswith('problem')}
    print('IN', act.name, 'problems', json.dumps(prob), '| expected max depth', max([v[1] for k, v in rep[act.name].items() if not k.startswith('problem')] or [0]))
json.dump(rep, open(outp, 'w'), indent=0)
