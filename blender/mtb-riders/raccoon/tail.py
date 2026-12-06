# tail.py <object> <out.blend> <deg> : pitch the raccoon's tail up about its root (same deformation for hi and low)
import bpy, sys, math
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
ob = bpy.data.objects[a[0]]; outp = a[1]; deg = float(a[2])
me = ob.data; n = len(me.vertices)
co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
root = np.array([-0.03, -0.03, -0.17])
d = np.array([-0.135, -0.129, 0.0]); d /= np.linalg.norm(d)
axis = np.cross(d, [0, 0, 1.0]); axis /= np.linalg.norm(axis)      # pitch axis (tail end goes up for +angle)
rel = co - root
along = rel @ d
inreg = (co[:, 0] < -0.0) & (co[:, 2] < 0.02) & (co[:, 2] > -0.32) & (co[:, 1] < 0.04)
t = np.clip((along - 0.0) / 0.06, 0, 1); w = t * t * (3 - 2 * t) * inreg
ang = math.radians(deg) * w
# Rodrigues per vertex (rotate rel about axis by -ang so the end rises)
k = axis; c = np.cos(-ang)[:, None]; s = np.sin(-ang)[:, None]
kx = np.cross(np.broadcast_to(k, rel.shape), rel)
kd = (rel @ k)[:, None] * k
new = rel * c + kx * s + kd * (1 - c)
co2 = root + new
# check direction: the tail centroid must go up
m = w > 0.5
print('TAIL moved', int((w > 0).sum()), 'centroid z before', co[m, 2].mean() if m.any() else 0, 'after', co2[m, 2].mean() if m.any() else 0)
me.vertices.foreach_set('co', co2.reshape(-1)); me.update()
if len(me.vertices) < 100000:
    # the tail mask for rig.py: 1 on the tail, ramping over 3 cm from the root ring
    tm = np.clip((along + 0.01) / 0.03, 0, 1) * inreg
    vgm = ob.vertex_groups.new(name='TailMask')
    for i in np.nonzero(tm > 0)[0]: vgm.add([int(i)], float(tm[i]), 'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=outp)
