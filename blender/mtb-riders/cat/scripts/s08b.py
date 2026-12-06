import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
from ridelib import *
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
R = Ride(T + "/hare_dec.glb", T + "/hare_points.json"); R.attach()
W0 = R.worlds(None, 0)
p, jn, wt = hare_mesh(R.g)
off, pt = sit_offset_w(p, jn, wt, W0[P + 'Hips'])
print('HARE sitpt', [round(x, 4) for x in pt], 'hips', [round(x, 4) for x in W0[P + 'Hips'].translation])
cm = json.load(open(T + '/cat_mesh.json')); rig = json.load(open(T + '/cat_rig.json'))
cw = Matrix(rig['world_rest']['Hips'])
offc, ptc = sit_offset_w(np.array(cm['pos']), np.array(cm['joints']), np.array(cm['weights']), cw)
print('CAT sitpt', [round(x, 4) for x in ptc], 'hips', [round(x, 4) for x in cw.translation])
for clip in R.clips:
    n = int(round(R.dur[clip] * 30)) + 1; rows = []
    for k in range(n):
        W = R.worlds(clip, k / 30.0)
        S = W[P + 'Hips'] @ off; SD = R.point(W, 'saddle'); Bq = W['mtb_bike'].to_quaternion()
        d = Bq.inverted() @ (S - SD); rows.append([d.x, d.y, d.z])
    a = np.array(rows) * 100
    print('SIT', clip, 'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f cm' % (a[:,0].min(), a[:,0].max(), a[:,1].min(), a[:,1].max(), a[:,2].min(), a[:,2].max()))
