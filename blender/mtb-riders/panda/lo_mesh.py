# lo_mesh.py <hi.blend> <out.blend> <target_tris> : decimate the Tripo panda to the budget (head kept denser)
import bpy, sys, bmesh, time
import numpy as np
args = sys.argv[sys.argv.index('--')+1:]
out, target = args[0], int(args[1]); HEADK=float(args[2]); HANDK=float(args[3])
t0=time.time()
hi = bpy.data.objects['PandaHi']
if 'PandaLo' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['PandaLo'])
lo = hi.copy(); lo.data = hi.data.copy(); lo.name = 'PandaLo'; lo.data.name='PandaLo'
bpy.context.scene.collection.objects.link(lo)
hi.hide_set(True); hi.hide_render=True
# stage 1: plain collapse to ~250k
if 'PandaS1' in bpy.data.objects:
    bpy.data.objects.remove(lo); lo = bpy.data.objects['PandaS1'].copy(); lo.data = lo.data.copy(); lo.name='PandaLo'; bpy.context.scene.collection.objects.link(lo)
else:
  bm0 = bmesh.new(); bm0.from_mesh(lo.data); bmesh.ops.remove_doubles(bm0, verts=bm0.verts, dist=2e-5); bm0.to_mesh(lo.data); bm0.free(); print('WELD', len(lo.data.vertices))
  m = lo.modifiers.new('d1','DECIMATE'); m.decimate_type='COLLAPSE'; m.ratio = 250000/len(lo.data.polygons); m.use_symmetry=True; m.symmetry_axis='Y'
  bpy.context.view_layer.objects.active = lo
  bpy.ops.object.modifier_apply(modifier='d1'); s1=lo.copy(); s1.data=lo.data.copy(); s1.name='PandaS1'; bpy.context.scene.collection.objects.link(s1); s1.hide_set(True); s1.hide_render=True
print('STAGE1', len(lo.data.polygons), time.time()-t0)
# weight: head (z>0.6) 1.0, hands 0.6, rest 0
me = lo.data; co = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
w = np.ones(len(co))
w = np.minimum(w, 1 - np.clip((co[:,2]-0.69)/0.02, 0, 1)*np.clip((0.21-np.abs(co[:,1]))/0.02,0,1)*HEADK)
w = np.minimum(w, 1 - np.clip((np.abs(co[:,1])-0.25)/0.03, 0, 1)*HANDK)
w = np.minimum(w, 1 - np.clip((0.07-co[:,2])/0.03, 0, 1)*HANDK)
vg = lo.vertex_groups.new(name='keep')
for i, x in enumerate(w):
    if x > 0: vg.add([i], float(x), 'REPLACE')
ratio = target/len(me.polygons)
for it in range(6):
    tmp = lo.copy(); tmp.data = lo.data.copy(); bpy.context.scene.collection.objects.link(tmp)
    m = tmp.modifiers.new('d2','DECIMATE'); m.decimate_type='COLLAPSE'; m.ratio=ratio; m.use_symmetry=True; m.symmetry_axis='Y'
    m.vertex_group='keep'; m.vertex_group_factor=1.0; m.invert_vertex_group=False
    m2 = tmp.modifiers.new('tri','TRIANGULATE')
    dg = bpy.context.evaluated_depsgraph_get(); e = tmp.evaluated_get(dg); n = len(e.data.polygons)
    print('TRY', ratio, n)
    if abs(n-target) < target*0.01 or it==5:
        bpy.context.view_layer.objects.active = tmp
        bpy.ops.object.modifier_apply(modifier='d2'); bpy.ops.object.modifier_apply(modifier='tri')
        bpy.data.objects.remove(lo); tmp.name='PandaLo'; tmp.data.name='PandaLo'; lo = tmp
        break
    bpy.data.objects.remove(tmp)
    ratio *= target/n
me = lo.data
# head / body / hand triangle split
co = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
fc = np.array([co[list(p.vertices)].mean(0) for p in me.polygons])
print('TRIS', len(me.polygons), 'head', int(((fc[:,2]>0.7)&(np.abs(fc[:,1])<0.2)).sum()), 'hands', int((np.abs(fc[:,1])>0.25).sum()), 'verts', len(me.vertices))
bm = bmesh.new(); bm.from_mesh(me)
nm = [e for e in bm.edges if not e.is_manifold]
print('NONMANIFOLD', len(nm), 'loose parts?')
bm.free()
lo.vertex_groups.clear()
for p in me.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=out, compress=False)
print('DONE', time.time()-t0)
