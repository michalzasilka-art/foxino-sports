# prep.py: import the Tripo raccoon, apply transforms, report, ortho shots, save hi blend
import bpy, sys, os, math
from mathutils import Vector
D = os.path.dirname(os.path.abspath(__file__))
sc = bpy.context.scene
for o in list(sc.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'rac_dec.glb'))
ob = [o for o in sc.objects if o.type == 'MESH'][0]
bpy.context.view_layer.objects.active = ob
for o in sc.objects: o.select_set(o == ob)
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in list(sc.objects):
    if o != ob: bpy.data.objects.remove(o)
me = ob.data
import numpy as np
co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
print('PREP verts', len(me.vertices), 'polys', len(me.polygons), 'min', co.min(0), 'max', co.max(0))
ob.name = 'RacHi'; me.name = 'RacHi'
print('PREP mats', [m.name for m in me.materials], [(n.name, n.image.size[:] if n.image else None) for m in me.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, 'rac_hi.blend'))
