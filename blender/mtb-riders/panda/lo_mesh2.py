# lo_mesh2.py: region budgets via edit-mode decimate on selections (head / hands / feet / rest), from the welded 250k PandaS1
import bpy, sys, bmesh
import numpy as np
args = sys.argv[sys.argv.index('--')+1:]
out = args[0]; B = dict(head=int(args[1]), hands=int(args[2]), rest=int(args[3])); target=int(args[4])
for nm in [o.name for o in bpy.data.objects if o.name.startswith('PandaLo')]: bpy.data.objects.remove(bpy.data.objects[nm])
s1 = bpy.data.objects['PandaS1']
lo = s1.copy(); lo.data = s1.data.copy(); lo.name='PandaLo'; lo.data.name='PandaLo'; bpy.context.scene.collection.objects.link(lo)
lo.hide_set(False)
for o in bpy.context.scene.objects: o.select_set(False)
bpy.context.view_layer.objects.active = lo; lo.select_set(True)
def region(fc, key):
    head = (fc[:,2]>0.70)&(np.abs(fc[:,1])<0.2)
    hands = np.abs(fc[:,1])>0.27
    return {'head': head, 'hands': hands, 'rest': ~head & ~hands}[key]
def fcent(me):
    co = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    return np.array([co[list(p.vertices)].mean(0) for p in me.polygons])
for key in ('head','hands','rest'):
    for it in range(4):
        me = lo.data; fc = fcent(me); sel = region(fc, key); n = int(sel.sum())
        if abs(n - B[key]) < B[key]*0.02: break
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT')
        bm = bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces:
            if sel[f.index]: f.select_set(True)
        bm.select_flush_mode(); bmesh.update_edit_mesh(me)
        print('DEC', key, it, n, B[key], len(me.polygons)); bpy.ops.mesh.decimate(ratio=min(1.0, B[key]/n), use_symmetry=True, symmetry_axis='Y')
        bpy.ops.mesh.select_all(action='DESELECT')
        bpy.ops.object.mode_set(mode='OBJECT')
    print('REGION', key, n, '->', int(region(fcent(lo.data), key).sum()), 'total', len(lo.data.polygons))
# final pass to the exact target
for it in range(5):
    n = len(lo.data.polygons)
    if n <= target: break
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.decimate(ratio=target/n, use_symmetry=True, symmetry_axis='Y')
    bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT')
fc = fcent(lo.data)
print('TRIS', len(lo.data.polygons), {k:int(region(fc,k).sum()) for k in ('head','hands','rest')}, 'verts', len(lo.data.vertices))
for p in lo.data.polygons: p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=out, compress=False)
