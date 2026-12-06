# where on the bike are the 'problem' hits: bike-local coords (unscaled) of the inside bike verts for clip:frame list
import bpy, sys, json
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import rd_pose, rd_qa
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; glb, shots = a[0], a[1]
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb)
body = rd_qa.body_obj(sc); VG = {g.index: g.name.replace('mixamorig:', '') for g in body.vertex_groups}
dom = {v.index: (VG[sorted(v.groups, key=lambda g: -g.weight)[0].group] if v.groups else '?') for v in body.data.vertices}
bike = bpy.data.objects['mtb_bike']
DIRS = [Vector(d).normalized() for d in ((0.0013, 0.0007, 1), (0.001, 0.002, -1), (1, 0.002, 0.001))]
for spec in shots.split(','):
    clip, f = spec.split(':'); rd_pose.set_action(sc, clip); sc.frame_set(int(f))
    dg = bpy.context.evaluated_depsgraph_get(); bvs, bps = rd_qa.world_mesh(body, dg); tree = BVHTree.FromPolygons(bvs, bps)
    Bi = bike.matrix_world.inverted()
    for o in rd_qa.bike_meshes(sc):
        vs, _ = rd_qa.world_mesh(o, dg); hits = []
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
            if 'Hand' in bp or 'Foot' in bp or 'Toe' in bp: continue
            l = Bi @ v; hits.append((bp, round(dist, 3), round(l.x, 3), round(l.y, 3), round(l.z, 3)))
        if hits:
            hits.sort(key=lambda h: -h[1]); print('WH', spec, o.name, len(hits), hits[:6])
