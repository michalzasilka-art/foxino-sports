import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
from ridelib import *
T = r"C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/a-tmp"
R = Ride(T + "/hare_dec.glb", T + "/hare_points.json"); R.attach()
W0 = R.worlds(None, 0)
so, depth = sit_offset(R.g, W0[P + 'Hips'])
print('hare sit depth below hips', depth)
def palm(W, s): return (W[P + s + 'Hand'].translation + W[P + s + 'HandMiddle1'].translation) * 0.5
stats = {}
for clip in R.clips:
    n = int(round(R.dur[clip] * 30)) + 1
    rows = []
    for k in range(n):
        t = k / 30.0; W = R.worlds(clip, t)
        S = W[P + 'Hips'] @ so; SD = R.point(W, 'saddle')
        Bq = W['mtb_bike'].to_quaternion()
        d = Bq.inverted() @ (S - SD)
        hl = (palm(W, 'Left') - R.point(W, 'gripL')).length; hr = (palm(W, 'Right') - R.point(W, 'gripR')).length
        fl = (W[P + 'LeftToeBase'].translation - R.point(W, 'pedL')).length; fr = (W[P + 'RightToeBase'].translation - R.point(W, 'pedR')).length
        legL = (W[P + 'LeftUpLeg'].translation - W[P + 'LeftFoot'].translation).length / (0.1441 + 0.135)
        armL = (W[P + 'LeftArm'].translation - W[P + 'LeftHand'].translation).length / (0.0821 + 0.0886)
        rows.append([round(x, 3) for x in (d.length, d.x, d.y, d.z, hl, hr, fl, fr, legL, armL)])
    a = np.array(rows)
    stats[clip] = {'sit|d| min/max': [a[:, 0].min(), a[:, 0].max()], 'sit dy min/max': [a[:, 2].min(), a[:, 2].max()],
                   'hand L/R max': [a[:, 4].max(), a[:, 5].max()], 'hand L/R min': [a[:, 4].min(), a[:, 5].min()], 'foot max': [a[:, 6].max(), a[:, 7].max()],
                   'legext min/max': [a[:, 8].min(), a[:, 8].max()], 'armext min/max': [a[:, 9].min(), a[:, 9].max()]}
    print('ST', clip, json.dumps({k: [round(float(x), 3) for x in v] for k, v in stats[clip].items()}))
