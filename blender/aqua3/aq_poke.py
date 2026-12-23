"""does a rock come through its moss? blender -b --factory-startup -P aq_poke.py -- aqua3-full.glb : looks down on the Gorge in every version; a spot of rock with moss all around it is one that pokes through"""
import bpy, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 1])
for n in ('Gorge', 'Gorge_LOD1'):
    o = bpy.data.objects[n]
    t = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    m = [o.data.materials[p.material_index].name for p in o.data.polygons]
    s, hits = 0.12, {}
    for i in range(-150, 151):
        for j in range(-90, 91):
            h = t.ray_cast(V((i * s, j * s, 8)), V((0, 0, -1)))
            if h[0] is not None:
                hits[i, j] = (m[h[2]], h[0].z)
    P = [(k, round(z, 1)) for k, (w, z) in hits.items() if w == 'M_AqWet' and sum(hits.get((k[0] + a * r, k[1] + b * r), ('', 0))[0] == 'M_Toy' for r in (3, 6) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1))) >= 13]
    print('POKE', n, 'moss', sum(w == 'M_Toy' for w, _ in hits.values()), 'pokes', len(P), [(round(k[0] * s, 1), round(k[1] * s, 1), z) for k, z in P if k[0] % 2 == 0 or len(P) < 12])
