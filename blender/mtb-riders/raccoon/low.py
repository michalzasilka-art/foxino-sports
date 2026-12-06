# low.py <voxel> <target_tris> <out.blend> : voxel remesh + decimate the hi raccoon into RacLow
import bpy, sys, bmesh, time
a = sys.argv[sys.argv.index('--') + 1:]
vox, target, outp = float(a[0]), int(a[1]), a[2]
t0 = time.time()
hi = bpy.data.objects['RacHi']
me = hi.data.copy(); lo = bpy.data.objects.new('RacLow', me); bpy.context.scene.collection.objects.link(lo)
me.materials.clear()
for o in bpy.context.scene.objects: o.select_set(o == lo)
bpy.context.view_layer.objects.active = lo
m = lo.modifiers.new('rm', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True
bpy.ops.object.modifier_apply(modifier='rm')
print('LOW voxel', len(lo.data.polygons), time.time() - t0)
# keep only the biggest island
bm = bmesh.new(); bm.from_mesh(lo.data)
islands = []; seen = set()
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; isl = []; seen.add(v.index)
    while st:
        x = st.pop(); isl.append(x)
        for e in x.link_edges:
            o = e.other_vert(x)
            if o.index not in seen: seen.add(o.index); st.append(o)
    islands.append(isl)
islands.sort(key=len, reverse=True)
print('LOW islands', [len(i) for i in islands[:6]])
for isl in islands[1:]:
    bmesh.ops.delete(bm, geom=isl, context='VERTS')
bm.to_mesh(lo.data); bm.free()
n = len(lo.data.polygons) * 2
d = lo.modifiers.new('dc', 'DECIMATE'); d.decimate_type = 'COLLAPSE'; d.ratio = target / max(1, sum(len(p.vertices) - 2 for p in lo.data.polygons)); d.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier='dc')
tris = sum(len(p.vertices) - 2 for p in lo.data.polygons)
print('LOW decimated tris', tris, 'verts', len(lo.data.vertices), time.time() - t0)
bpy.ops.object.shade_smooth()
bpy.data.objects.remove(hi)
bpy.ops.wm.save_as_mainfile(filepath=outp)
