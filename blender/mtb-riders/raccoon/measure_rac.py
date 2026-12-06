import bpy, numpy as np
ob = bpy.data.objects['RacHi']; me = ob.data
co = np.zeros(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
x, y, z = co[:, 0], co[:, 1], co[:, 2]
print('M ground z', z.min())
# legs: left leg y>0, exclude tail x<-0.04
for zz in np.arange(-0.49, -0.05, 0.02):
    for side, s in (('L', 1), ('R', -1)):
        m = (np.abs(z - zz) < 0.004) & (s * y > 0.005) & (x > -0.04) & (np.abs(y) < 0.2)
        if m.sum() > 20:
            print('LEG', side, round(float(zz), 3), 'n', int(m.sum()), 'cx', round(float(x[m].mean()), 4), 'cy', round(float(y[m].mean()), 4), 'xr', round(float(x[m].min()), 3), round(float(x[m].max()), 3), 'yr', round(float(y[m].min()), 3), round(float(y[m].max()), 3))
# torso/head widths along z (|y| < 0.25, x > -0.04)
for zz in np.arange(-0.3, 0.5, 0.02):
    m = (np.abs(z - zz) < 0.004) & (x > -0.06)
    if m.sum() > 20:
        print('BODY', round(float(zz), 3), 'n', int(m.sum()), 'xr', round(float(x[m].min()), 3), round(float(x[m].max()), 3), 'yr', round(float(y[m].min()), 3), round(float(y[m].max()), 3))
# arms: slices along y
for yy in np.arange(0.06, 0.47, 0.02):
    for side, s in (('L', 1), ('R', -1)):
        m = (np.abs(s * y - yy) < 0.003) & (z > 0.0)
        if m.sum() > 20:
            print('ARM', side, round(float(yy), 3), 'n', int(m.sum()), 'cx', round(float(x[m].mean()), 4), 'cz', round(float(z[m].mean()), 4), 'xr', round(float(x[m].min()), 3), round(float(x[m].max()), 3), 'zr', round(float(z[m].min()), 3), round(float(z[m].max()), 3))
# tail region
m = (x < -0.04) & (z < 0.0) & (z > -0.35)
print('TAIL n', int(m.sum()), 'min', co[m].min(0), 'max', co[m].max(0), 'mean', co[m].mean(0))
