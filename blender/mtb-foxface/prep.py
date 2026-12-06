# prep.py: decoded foxino-ride GLB -> face work blend (Body in the canonical face frame: Z up, face toward -Y, merged seams)
# blender -b --factory-startup -P prep.py -- dec.glb out.blend map.json
#  canonical = glTF bind space with the usual Y-up -> Z-up turn: (gx, -gz, gy). Body keeps the glTF vertex order before the merge;
#  map.json gives, for every glTF vertex, its merged Body vertex.
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Matrix
a = sys.argv[sys.argv.index('--') + 1:]
src, out, mp = a[0], a[1], a[2]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.context.scene.render.fps = 30   # the clips' keys are 1/30 s apart: whole frames
bpy.ops.import_scene.gltf(filepath=src, merge_vertices=False)
sc = bpy.context.scene
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
body = [o for o in sc.objects if o.type == 'MESH' and o.find_armature()][0]
ico = bpy.data.objects.get('Icosphere')
if ico:
    for pb in arm.pose.bones: pb.custom_shape = None
    bpy.data.objects.remove(ico)
me = body.data
NG = len(me.vertices)
# mesh local (Blender) = (gz, gx, gy); canonical = (gx, -gz, gy) = Rz(-90) @ local
R = Matrix.Rotation(-1.5707963267948966, 4, 'Z')
mw = body.matrix_world.copy(); ml = body.matrix_local.copy()
me.transform(R, shape_keys=True)   # (the QA blend has the morph targets as shape keys)
body.matrix_local = ml @ R.inverted()
# merge exact duplicates (UV / normal seams), remember the map
P0 = np.array([v.co[:] for v in me.vertices])
import os
if os.environ.get('NOMERGE') != '1':          # the QA blend keeps the GLB's own vertices (NOMERGE=1)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me); bm.free(); me.update()
P1 = np.array([v.co[:] for v in me.vertices])
from mathutils.kdtree import KDTree
kd = KDTree(len(P1))
for i, p in enumerate(P1): kd.insert(p, i)
kd.balance()
gmap = []; worst = 0.0
for p in P0:
    co, i, d = kd.find(p); gmap.append(i); worst = max(worst, d)
body.name = 'Body'; me.name = 'Body'; arm.name = 'Foxino'
for o in sc.objects:                # no NLA tracks: one clip at a time, set by setclip() in the tools
    ad = o.animation_data
    if ad:
        for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
        ad.action = None
for act in bpy.data.actions: act.use_fake_user = True
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
# the face scripts read the largest picture: keep only the base colour there
bc = [im for im in bpy.data.images if 'BaseColor' in im.name][0]
bc.pack()
# KHR_texture_transform came in as Mapping nodes: bake it into the UVs (the face scripts sample the picture by UV) and drop the nodes
mat = me.materials[0]; nt = mat.node_tree; maps = [n for n in nt.nodes if n.type == 'MAPPING']
Lc = tuple(maps[0].inputs['Location'].default_value); Sc = tuple(maps[0].inputs['Scale'].default_value)
for mn in maps:
    src_ = mn.inputs['Vector'].links[0].from_socket; dst = [l.to_socket for l in mn.outputs['Vector'].links]
    for d_ in dst: nt.links.new(src_, d_)
    nt.nodes.remove(mn)
uvd = me.uv_layers.active.data
U = np.array([d.uv[:] for d in uvd]); U = U * np.array(Sc[:2]) + np.array(Lc[:2])
uvd.foreach_set('uv', U.astype(np.float32).ravel())
json.dump({'gmap': gmap, 'NG': NG, 'NB': len(P1), 'R': [list(r) for r in R], 'basecolor': bc.name, 'size': list(bc.size), 'uvL': Lc[:2], 'uvS': Sc[:2]}, open(mp, 'w'))
print('PREP keys', [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else None)
print('PREP glTF verts', NG, '-> Body verts', len(P1), 'tris', len(me.polygons), 'merge worst', worst, 'image', bc.name, tuple(bc.size))
bpy.ops.wm.save_as_mainfile(filepath=out)
