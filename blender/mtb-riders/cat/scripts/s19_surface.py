# s19_surface.py: surface contact table for one decoded ride GLB (cat or hare), every frame of every clip.
#   blender -b --factory-startup -P s19_surface.py -- <ride_dec.glb> <hare_points.json> <out.json> [hare_out.json]
# Contact frames come from HARE (joint test as s13: hand <= 3 cm, toe <= 6.5 cm, seated = sit point within 2 cm of the
# saddle top and over it, standing clips excluded): give hare's own out.json as the 4th argument for the cat.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import numpy as np
from ridelib import *
from surf import *
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; glb, pts, outp = a[0], a[1], a[2]; ref = json.load(open(a[3])) if len(a) > 3 else None
STEP = int(os.environ.get('STEP', 1)); ONLY = os.environ.get('ONLY')
R = Ride(glb, pts); R.attach(); g = R.g
bn = [i for i, n in enumerate(g.j['nodes']) if n.get('skin') is not None][0]; nd = g.j['nodes'][bn]
pr = g.j['meshes'][nd['mesh']]['primitives'][0]; sk = g.j['skins'][nd['skin']]
order = [g.names[i][len(P):] for i in sk['joints']]
ib = g.acc(sk['inverseBindMatrices']); IBM = {order[k]: ib[k].reshape(4, 4).T for k in range(len(order))}
body = Body(g.acc(pr['attributes']['POSITION']), g.acc(pr['attributes']['JOINTS_0']), g.acc(pr['attributes']['WEIGHTS_0']),
            g.acc(pr['indices']).ravel(), order, ibm=IBM)
bike = Bike(g, R.pts); MT = Meter(body, bike)
W0 = R.worlds(None, 0); MT.setup_frame(W0)
hp, hj, hw = hare_mesh(g); off, _ = sit_offset_w(hp, hj, hw, W0[P + 'Hips']) if ref is None else (None, None)
STANDING = {'ready', 'pump', 'tuck'}
rep = {'file': os.path.basename(glb), 'clips': {}}
for clip in R.clips:
    if ONLY and clip not in ONLY.split(','): continue
    n = int(round(R.dur[clip] * 30)) + 1; rows = []
    for k in range(0, n, STEP):
        t = min(k / 30.0, R.dur[clip]); W = R.worlds(clip, t)
        V = body.skin({j: W[P + j] for j in order})
        m = MT.measure(V, W)
        row = {'f': k, 'seat': m['seat'], 'handL': m['handL'], 'handR': m['handR'], 'footL': m['footL'], 'footR': m['footR'],
               'inside': {'|'.join(kk): round(v, 4) for kk, v in m['inside'].items()}}
        if ref is None:   # hare: contact flags from its joints
            fl = {}
            for s_, gk, pk in (('L', 'gripL', 'pedL'), ('R', 'gripR', 'pedR')):
                S_ = 'Left' if s_ == 'L' else 'Right'
                palm = (W[P + S_ + 'Hand'].translation + W[P + S_ + 'HandMiddle1'].translation) * 0.5
                fl['hand' + s_] = (palm - R.point(W, gk)).length <= 0.03
                fl['foot' + s_] = (W[P + S_ + 'ToeBase'].translation - R.point(W, pk)).length <= 0.065
            B = W['mtb_bike']; sb = B.inverted() @ (W[P + 'Hips'] @ off)
            Bn, Bi, s = bike.frame_of(W); sbm = xf(Bi, np.array([list(W[P + 'Hips'] @ off)]))[0]
            x0, x1, z0, z1, top = MT.sbox
            fl['seat'] = clip not in STANDING and x0 < sbm[0] < x1 and (z0 - 0.02) < sbm[2] < (z1 + 0.02) and sbm[1] - top < 0.02 + 0.02
            row['contact'] = fl
        else:
            row['contact'] = ref['clips'][clip]['rows'][k // STEP]['contact']
        rows.append(row)
    # worst per clip
    cf = lambda key: [r for r in rows if r['contact'].get(key)]
    w = {}
    seat = [r['seat'] for r in cf('seat') if r['seat'] is not None]
    w['seat_gap'] = max([max(0, x) for x in seat] or [None]) if seat else None
    w['seat_sink'] = max([max(0, -x) for x in seat] or [None]) if seat else None
    w['seat_miss'] = sum(1 for r in cf('seat') if r['seat'] is None)
    w['hand'] = max([r['hand' + s_] for s_ in 'LR' for r in cf('hand' + s_)] or [None]) if any(cf('handL') + cf('handR')) else None
    fv = [r['foot' + s_] for s_ in 'LR' for r in cf('foot' + s_) if r['foot' + s_] is not None]
    w['foot_gap'] = max([max(0, x) for x in fv]) if fv else None
    w['foot_sink'] = max([max(0, -x) for x in fv]) if fv else None
    w['foot_miss'] = sum(1 for s_ in 'LR' for r in cf('foot' + s_) if r['foot' + s_] is None)
    ins = {}
    for r in rows:
        for kk, v in r['inside'].items():
            c = classify(tuple(kk.split('|')))
            # the grip / sole limits are for the hand holding / the foot on the pedal (hare's contact); letting go,
            # a hand or shoe in the bike counts as any other overlap (1 cm)
            bp = kk.split('|')[2]; sd = 'L' if bp.startswith('Left') else 'R'
            if c == 'grip' and not r['contact'].get('hand' + sd): c = 'other'
            if c == 'sole' and not r['contact'].get('foot' + sd): c = 'other'
            if v > ins.get(c, (0,))[0]: ins[c] = (v, r['f'], kk)
    w['inside'] = ins
    rep['clips'][clip] = {'worst': w, 'rows': rows}
    fmt = lambda x: None if x is None else round(x * 100, 2)
    print('SF', clip, 'seat gap/sink', fmt(w['seat_gap']), fmt(w['seat_sink']), 'miss', w['seat_miss'], '| hand', fmt(w['hand']),
          '| foot gap/sink', fmt(w['foot_gap']), fmt(w['foot_sink']), 'miss', w['foot_miss'], '| inside', {c: (fmt(v[0]), v[1], v[2]) for c, v in ins.items()})
json.dump(rep, open(outp, 'w'), default=lambda o: float(o) if isinstance(o, (np.floating,)) else bool(o) if isinstance(o, np.bool_) else str(o))
print('SF_DONE')
