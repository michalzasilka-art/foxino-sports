# s13_contacts.py: the contact table, cat vs hare, on the shipped (decoded) files, every frame of every clip at 30 fps.
#   blender -b --factory-startup -P s13_contacts.py -- <hare_dec.glb> <cat_dec.glb> <hare_points.json> <out.json>
# hand: palm centre (half way wrist -> middle knuckle) to the grip centre; foot: ToeBase to the pedal top centre;
# seat: the sit point (lowest pelvis skin at the midline, fixed in the Hips frame) to the saddle top under it (vertical gap).
# Contact frames come from hare: hand <= 3 cm, foot <= 6.5 cm (hare's resting offset is 5.9 cm), seated = hare's sit point
# within 2 cm above its saddle surface (or sunk in) and over the saddle (|x| < 3.5 cm), standing clips (ready, pump, tuck) excluded.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import numpy as np
from ridelib import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
hare, cat, pts, outp = sys.argv[sys.argv.index('--') + 1:][:4]
STANDING = {'ready', 'pump', 'tuck'}
def setup(f):
    R = Ride(f, pts); R.attach(); W0 = R.worlds(None, 0)
    p, jn, wt = hare_mesh(R.g)
    off, _ = sit_offset_w(p, jn, wt, W0[P + 'Hips'])
    g = R.g; fn = [i for i, n in enumerate(g.j['nodes']) if n.get('mesh') is not None and g.parent.get(i) == g.node('frame')][0]
    nd = g.j['nodes'][fn]; q = g.acc(g.j['meshes'][nd['mesh']]['primitives'][0]['attributes']['POSITION'])
    fv = np.array(nd.get('translation', [0, 0, 0])) + np.array(nd.get('scale', [1, 1, 1])) * q
    fi = g.acc(g.j['meshes'][nd['mesh']]['primitives'][0]['indices']).astype(int).reshape(-1, 3)
    R.sbvh = BVHTree.FromPolygons([Vector(v) for v in fv], [tuple(t) for t in fi]); R.off = off
    R.ytop = float(fv[fv[:, 2] > R.pts['crankAxle'][2] - 0.02, 1].max())
    sad = fv[(fv[:, 2] > R.pts['crankAxle'][2] - 0.02) & (fv[:, 1] > R.ytop - 0.06)]; R.sz = (float(sad[:, 2].min()) + 0.005, float(sad[:, 2].max()) - 0.005)
    return R
Hh, Cc = setup(hare), setup(cat)
def frame(R, clip, t):
    W = R.worlds(clip, t); o = {}
    for s_, gk, pk in (('Left', 'gripL', 'pedL'), ('Right', 'gripR', 'pedR')):
        palm = (W[P + s_ + 'Hand'].translation + W[P + s_ + 'HandMiddle1'].translation) * 0.5
        o['hand' + s_[0]] = (palm - R.point(W, gk)).length
        o['foot' + s_[0]] = (W[P + s_ + 'ToeBase'].translation - R.point(W, pk)).length
    B = W['mtb_bike']; sb = B.inverted() @ (W[P + 'Hips'] @ R.off)
    hit = R.sbvh.ray_cast(Vector((sb.x, R.ytop + 0.05, min(max(sb.z, R.sz[0]), R.sz[1]))), Vector((0, -1, 0)), 0.12)
    sy = hit[0].y if hit[0] is not None else None
    sc = B.to_scale().x
    o['seat'] = None if sy is None else (sb.y - sy) * sc
    o['seat_x'] = sb.x
    return o
rep = {'clips': {}, 'worst': {}}
W = {k: {'cat': [0, ''], 'hare': [0, '']} for k in ('hand', 'foot', 'seat')}
for clip in Hh.clips:
    n = int(round(Hh.dur[clip] * 30)) + 1; rows = []
    cw = {k: [0, 0] for k in ('hand', 'foot', 'seat')}; cnt = {k: 0 for k in cw}
    for k in range(n):
        t = min(k / 30.0, Hh.dur[clip]); h = frame(Hh, clip, t); c = frame(Cc, clip, t)
        for s_ in 'LR':
            if h['hand' + s_] <= 0.03:
                cnt['hand'] += 1; cw['hand'] = [max(cw['hand'][0], c['hand' + s_]), max(cw['hand'][1], h['hand' + s_])]
            if h['foot' + s_] <= 0.065:
                cnt['foot'] += 1; cw['foot'] = [max(cw['foot'][0], c['foot' + s_]), max(cw['foot'][1], h['foot' + s_])]
        if clip not in STANDING and h['seat'] is not None and h['seat'] <= 0.02 and abs(h['seat_x']) < 0.035 and c['seat'] is not None:
            cnt['seat'] += 1; cw['seat'] = [max(cw['seat'][0], abs(c['seat'])), max(cw['seat'][1], abs(h['seat']))]
        rows.append({'t': round(t, 4), 'cat': {k: (round(v, 4) if v is not None else None) for k, v in c.items()}, 'hare': {k: (round(v, 4) if v is not None else None) for k, v in h.items()}})
    if clip in STANDING:  # standing: the pelvis must stay above the saddle
        cw['seat_min_clear_cat'] = min(r['cat']['seat'] for r in rows if r['cat']['seat'] is not None)
    rep['clips'][clip] = {'contact_frames': cnt, 'worst_cat_hare_m': cw, 'rows': rows}
    for k in ('hand', 'foot', 'seat'):
        if cnt[k]:
            if cw[k][0] > W[k]['cat'][0]: W[k]['cat'] = [cw[k][0], clip]
            if cw[k][1] > W[k]['hare'][0]: W[k]['hare'] = [cw[k][1], clip]
    print('CT', clip, json.dumps({k: [round(x * 100, 2) for x in v] if isinstance(v, list) else round(v * 100, 2) for k, v in cw.items()}), 'frames', cnt)
rep['worst'] = W
print('WORST (cm)', json.dumps({k: {r: [round(v[0] * 100, 2), v[1]] for r, v in d.items()} for k, d in W.items()}))
json.dump(rep, open(outp, 'w'))
