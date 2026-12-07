# p3_grid.py - Ollie (otter) pass 3, trick_tabletop: the depth of the deepest counted body / bike overlap on a grid of
# hips offsets (bike frame) x left-knee swings, frame by frame (the input of p3_path.py, which picks the smoothest
# path through the clear cells).
#   blender -b --factory-startup -P p3_grid.py -- <fdec glb> <bike_geo.json> <ot_anim.json> <clip> <frames a,b,c> <out.json>
import bpy, sys, os, json, math, itertools, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3_qa as Q
from p3_fix import Clip
a = sys.argv[sys.argv.index('--') + 1:]
GLB, GEO, AIN, CN, FR, OUT = a[:6]
Q.setup(GLB, GEO); R = Q.R
clip = Clip(R, json.load(open(AIN)), CN)
GX = [x / 1000 for x in range(-60, 61, 15)]; GY = [y / 1000 for y in range(int(os.environ.get('P3_GRID_Y0', '0')), int(os.environ.get('P3_GRID_Y0', '0')) + 81, 10)]; GZ = [z / 1000 for z in (0, 25, 50)]
GL = [math.radians(l) for l in range(-75, 76, 15)]
PARTS = ['frame', 'crank', 'pedal_R', 'wheel_rear', 'wheel_front', 'fork_bars']
# P3_HARE_SQ=<hare's ot_surfqa json>: the seat frames count the seat gap too
SEAT = json.load(open(os.environ['P3_HARE_SQ']))['flags'][CN] if os.environ.get('P3_HARE_SQ') else None
res = {'GX': GX, 'GY': GY, 'GZ': GZ, 'GL': GL, 'frames': {}}
t0 = time.time()
for f in [int(x) for x in FR.split(',')]:
    D = np.zeros((len(GX), len(GY), len(GZ), len(GL)))
    for (i, hx), (j, hy), (k, hz) in itertools.product(enumerate(GX), enumerate(GY), enumerate(GZ)):
        clip.reset_frame(f); clip.move_hips(f, np.array([hx, hy, hz]))
        keep = {b: clip.rot[b][f].copy() for b in clip.bones}
        for l, ll in enumerate(GL):
            for b in keep: clip.rot[b][f] = keep[b].copy()
            clip.swing(f, 'LL', ll)
            Wm, V, rows, info = Q.frame_eval(CN, f, clip.ov(f), parts=PARTS)
            rs = [r[0] for r in rows if not r[5]]; D[i, j, k, l] = max(rs) if rs else 0.0
            if SEAT and SEAT[f]['seat']:      # hare sits here: the seat gap (> 4 mm) / sink (> 7.5 mm) counts like an overlap
                g = info['seat_gap_mm'] / 1000.0; ex = max(0.0, g - 0.004, -g - 0.0075)
                if ex > 0: D[i, j, k, l] = max(D[i, j, k, l], 0.0038 + ex)
    res['frames'][f] = D.round(5).tolist()
    print('GRID', f, 'clear cells', int((D < 0.0033).sum()), 'of', D.size, 'min', round(float(D.min()) * 1000, 1), 'time', round(time.time() - t0), flush=True)
    json.dump(res, open(OUT, 'w'))
