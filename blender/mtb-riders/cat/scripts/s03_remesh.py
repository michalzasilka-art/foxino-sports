import bpy, math, numpy as np, sys, time
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
TARGET = int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 3000
bpy.ops.wm.open_mainfile(filepath=T + "/cat_hi.blend")
hi = bpy.data.objects['cat_hi']; me = hi.data
co = np.load(T + "/hi_co.npy")
# --- tail bend: tail = behind the body (y > 0.035) below the shirt hem (z < 0.50)
root = np.array([0.0, 0.035, 0.48])
m = (co[:,1] > 0.035) & (co[:,2] < 0.50) & (co[:,2] > 0.15)
p = co[m] - root
d = np.linalg.norm(p[:,1:], axis=1)
w = np.clip(d / 0.06, 0, 1); w = w*w*(3-2*w)
th = math.radians(96) * w
c, s = np.cos(th), np.sin(th)
y2 = p[:,1]*c - p[:,2]*s; z2 = p[:,1]*s + p[:,2]*c
p[:,1] = y2; p[:,2] = z2
co2 = co.copy(); co2[m] = p + root
print('TAIL verts', int(m.sum()), 'new tail z max', float(co2[m][:,2].max()), 'y max', float(co2[m][:,1].max()))
me.vertices.foreach_set('co', co2.ravel()); me.update()
np.save(T + "/hi_co_tail.npy", co2)
bpy.ops.wm.save_as_mainfile(filepath=T + "/cat_hi_t.blend")
# --- low: voxel remesh -> decimate -> quadriflow
t0 = time.time()
lo = hi.copy(); lo.data = hi.data.copy(); lo.name = 'cat_lo'; bpy.context.collection.objects.link(lo)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
lo.data.remesh_voxel_size = 0.0035
bpy.ops.object.voxel_remesh()
print('VOXEL faces', len(lo.data.polygons), time.time()-t0)
md = lo.modifiers.new('dec', 'DECIMATE'); md.ratio = 120000 / max(1, len(lo.data.polygons))
bpy.ops.object.modifier_apply(modifier='dec')
print('DEC faces', len(lo.data.polygons), time.time()-t0)
bpy.ops.object.quadriflow_remesh(target_faces=TARGET, use_preserve_sharp=False, use_preserve_boundary=False, use_mesh_symmetry=False, smooth_normals=False, seed=0)
print('QF faces', len(lo.data.polygons), 'tris', sum(len(p.vertices)-2 for p in lo.data.polygons), time.time()-t0)
for p_ in lo.data.polygons: p_.use_smooth = True
# keep only lo in this file
bpy.data.objects.remove(hi)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=T + f"/cat_lo_{TARGET}.blend")
