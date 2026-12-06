# qa_in.py <decoded.glb> <clip@frame,...> : which body parts hold the bike vertices that are inside the body
import bpy, sys, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-foxface')
sys.path.insert(0, r'C:/Users/micha/Pictures/Claude Folder/Main Session/fs-int/blender/mtb-ready')
from cliputil import setclip
import rd_qa
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.import_scene.gltf(filepath=a[0]); sc = bpy.context.scene
body = rd_qa.body_obj(sc); VG = {g.index: g.name[10:] for g in body.vertex_groups}
parts = {o.parent.name if o.parent else o.name: o for o in rd_qa.bike_meshes(sc)}
dirs = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
shots = []
for sh in a[1].split(','):
    if '@' in sh: shots.append(sh)
    else:
        c, r = sh.split(':'); f0, f1, st = map(int, r.split('-')) if r.count('-') == 2 else (*map(int, r.split('-')), 1)
        shots += [f'{c}@{f}' for f in range(f0, f1 + 1, st)]
skip = set((a[2] if len(a) > 2 else 'fork_bars').split('+'))
for sh in shots:
    clip, fr = sh.split('@'); setclip(clip, int(fr))
    dg = bpy.context.evaluated_depsgraph_get()
    bvs, bps = rd_qa.world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    rep = {}
    for name, o in parts.items():
        if name in skip: continue
        vs, _ = rd_qa.world_mesh(o, dg); cnt = collections.Counter(); dm = collections.defaultdict(float)
        for v in vs:
            loc, nor, idx, dist = tree.find_nearest(v, 0.08)
            if loc is None or (v - loc).dot(nor) >= 0 or dist <= 0.003: continue
            odd = 0
            for d in dirs:
                o2 = v.copy(); h = 0
                for _ in range(24):
                    r = tree.ray_cast(o2, d, 3.0)
                    if r[0] is None: break
                    h += 1; o2 = r[0] + d * 1e-5
                odd += h % 2
            if odd < 2: continue
            pv = body.data.polygons[idx].vertices[0]
            gs = max(body.data.vertices[pv].groups, key=lambda g: g.weight)
            b = VG[gs.group]; cnt[b] += 1; dm[b] = max(dm[b], round(dist, 4))
        if cnt: rep[name] = {k: (c, dm[k]) for k, c in cnt.most_common(4)}
    print('QAIN', sh, rep)
