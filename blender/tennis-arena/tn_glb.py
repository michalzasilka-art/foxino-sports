"""the built files themselves -> npz for tn_look.py (so the picture shows what is delivered, not what I meant).
    blender -b --factory-startup -P tn_glb.py -- <folder with arena-full.glb, places.json> <out.npz> [near] [lod1] [only=Name,Name] [at=x,y,z (single things at the origin)] [racket]"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

a = sys.argv[sys.argv.index('--') + 1:]
opt = a[2:]
only = next((o[5:].split(',') for o in opt if o.startswith('only=')), None)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(a[0], ('racket' if 'racket' in opt else 'arena') + '-full.glb'))
PL = json.load(open(os.path.join(a[0], 'places.json')))
d, items, k, T = {}, [], 0, {}
for ob in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
    n = ob.name.split('_LOD')[0]
    if ('_LOD' in ob.name) != ('lod1' in opt) and not (n == 'Screen'):
        continue
    if only is not None:
        if n not in only:
            continue
    elif ('Near' in n and 'near' not in opt) or (n == 'Cut' and 'near' in opt):
        continue
    me = ob.data
    me.calc_loop_triangles()
    nl, nt = len(me.loops), len(me.loop_triangles)
    vi = np.empty(nl, 'i4')
    me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, 'f4')
    me.vertices.foreach_get('co', co)
    V = co.reshape(-1, 3)[vi]
    N = np.array([tuple(q.vector) for q in me.corner_normals], 'f4')
    ca = me.color_attributes[0]
    c = np.empty(len(ca.data) * 4, 'f4')
    ca.data.foreach_get('color', c)
    c = c.reshape(-1, 4)[:, :3]
    C = c[vi] if ca.domain == 'POINT' else c
    F = np.empty(nt * 3, 'i4')
    me.loop_triangles.foreach_get('loops', F)
    F = F.reshape(-1, 3)
    mi = np.empty(nt, 'i4')
    me.loop_triangles.foreach_get('material_index', mi)
    P = [Matrix.Translation((x, -z, y)) @ Matrix.Rotation(t, 4, 'Z') for x, y, z, t in PL.get(n, [[0, 0, 0, 0]])] if only is None else [Matrix()]
    T[n] = nt * len(P)
    for M in P:
        A = np.array(M @ ob.matrix_world, 'f4')
        for m, mt in enumerate(me.materials):
            s = mi == m
            if not s.any():
                continue
            b = next((q for q in mt.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None) if mt.use_nodes else None
            f = np.ones(3, 'f4')
            for q in mt.node_tree.nodes if mt.use_nodes else ():
                if q.type == 'MIX' and q.data_type == 'RGBA':
                    f = np.array([i for i in q.inputs if i.type == 'RGBA'][-1].default_value[:3], 'f4')
            d['V%d' % k], d['N%d' % k], d['C%d' % k], d['F%d' % k] = V @ A[:3, :3].T + A[:3, 3], N @ A[:3, :3].T, C * f if 'Shiny_' in mt.name else C, F[s]
            nm = mt.name
            items.append(dict(kind='glow' if 'Glow' in nm else 'toy', name=nm, spec=.5 if 'Shiny' in nm else .8 if 'Metal' in nm else .05, two=0, cast=int('Glow' not in nm and n not in ('Hills',))))
            k += 1
np.savez(a[1], meta=json.dumps(dict(items=items)), **d)
print('GLB', a[1], sum(T.values()), T)
