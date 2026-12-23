"""blender -b --factory-startup -P crowd_qa.py -- crowd-people.glb      1 the asset check on every person in both poses, 2 inside-out parts and holes: rays from all round"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.expanduser('~/.claude/skills/blender-asset-qa/scripts'))
sys.dont_write_bytecode = True
import qa_check

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 1])
OB = sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name)
bad, holes, kinds = 0, {}, {}
for o in OB:
    r = qa_check.run(objects=[o.name], profile='game', eps=.0005, tol=.001, uv=False)
    e = [str(x) for x in r.get('errors', [])]
    if '_mid' in o.name:
        e = [x for x in e if 'floating' not in x]                  # cards, meant so
    e = [x for x in e if not ('floating' in x and '(4 verts' in x)]    # eyes, mouth and the gap between the legs lie 12 mm in front, meant so
    if e:
        bad += 1
        print('QA', o.name, [x[:260] for x in e][:3])
    for x in r.get('warnings', []):
        k = str(x)[:60]
        kinds[k] = kinds.get(k, 0) + 1
    me = o.data
    me.calc_loop_triangles()
    T = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [t.vertices[:] for t in me.loop_triangles])
    n = m = 0
    where = {}
    for az in range(0, 360, 20) if '_near' in o.name else (*range(-60, 61, 20), *range(120, 241, 20)):     # (cards are only seen from in front and from behind)
        for el in (-5, 15, 35):
            d = V3((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
            u = d.cross(V3((0, 0, 1))).normalized()
            w = u.cross(d)
            for a in np.arange(-.7, .71, .05):
                for b in np.arange(-.95, 1.2, .05):
                    h = T.ray_cast(V3((0, 0, .9)) + d * 6 + u * a + w * b, -d, 12)
                    if h[0] is None:
                        continue
                    n += 1
                    if h[1].dot(d) < -1e-3:
                        m += 1
                        k = (round(h[0].x, 1), round(h[0].y, 1), round(h[0].z, 1))
                        where[k] = where.get(k, 0) + 1
    if m:
        holes[o.name] = (round(100 * m / n, 2), sorted(where.items(), key=lambda q: -q[1])[:3])
print('1 people with asset errors:', bad, 'of', len(OB))
print('  warnings:', kinds)
print('2 share of rays that hit an inside, in percent:')
for k, v in holes.items():
    print('  ', k, v)
