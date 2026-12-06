import bpy, math, numpy as np, json
from mathutils import Matrix
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
bpy.ops.wm.open_mainfile(filepath=T + "/cat_hi.blend")
o = bpy.data.objects['cat_hi']; me = o.data
n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1,3)
# rotate -90 about Z: (x,y) -> (y,-x)
R = np.array([[0,1,0],[-1,0,0],[0,0,1]], np.float32)
co = co @ R.T
co[:,2] -= co[:,2].min()
np.save(T + "/hi_co.npy", co)
me.vertices.foreach_set('co', co.ravel()); me.update()
bpy.ops.wm.save_as_mainfile(filepath=T + "/cat_hi.blend")
res = {}
# leg cross-sections (z levels), left (+x) side only
for z in np.arange(0.0, 0.50, 0.02):
    m = (np.abs(co[:,2]-z) < 0.004) & (co[:,0] > 0.0)
    if m.sum(): p = co[m]; res[f'legL z{z:.2f}'] = [round(float(v),3) for v in (p[:,0].mean(), p[:,1].mean(), p[:,0].min(), p[:,0].max(), p[:,1].min(), p[:,1].max(), m.sum())]
for x in np.arange(0.10, 0.45, 0.02):
    m = (np.abs(co[:,0]-x) < 0.004) & (co[:,2] > 0.6)
    if m.sum(): p = co[m]; res[f'armL x{x:.2f}'] = [round(float(v),3) for v in (p[:,1].mean(), p[:,2].mean(), p[:,1].min(), p[:,1].max(), p[:,2].min(), p[:,2].max(), m.sum())]
for z in np.arange(0.40, 1.0, 0.02):
    m = (np.abs(co[:,2]-z) < 0.004)
    p = co[m]; res[f'body z{z:.2f}'] = [round(float(v),3) for v in (p[:,0].min(), p[:,0].max(), p[:,1].min(), p[:,1].max(), m.sum())]
json.dump(res, open(T + "/sections.json", "w"), indent=0)
for k, v in res.items(): print('SEC', k, v)
