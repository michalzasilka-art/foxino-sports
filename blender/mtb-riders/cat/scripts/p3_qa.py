# p3_qa.py: pass-3 QA, the one measure for all four riders (BRIEF-P3.md), for one decoded ride GLB (cat or hare).
#   blender -b --factory-startup -P p3_qa.py -- <ride_dec.glb> <hare_points.json> <out.json> [hare_out.json]
# Every frame at 30 fps of every clip, on the skinned surface (linear blend skinning as three.js draws it), in the bike's
# metric frame (mtb_bike's world matrix without its scale), metres.
# 1. body in bike: deepest body vertex inside a bike part and deepest bike vertex inside the body (ray parity), classed:
#    wrap  = grip-rubber vertex inside the holding paw (not counted), grip = paw skin inside the grip rubber while holding
#    (contact limit 2 mm), sole = shoe in its own pedal while on it (3 mm), seattop = shorts / thigh skin into the saddle
#    top while seated (8 mm), body = everything else (5 mm: thigh / shin / foot vs top tube, saddle sides, cranks ...).
#    'dense' repeats the bike-in-body test with points sampled on the bike's triangles (<= 1 cm apart, not only vertices).
# 2. contacts: seat gap / sink, sole gap / sink on the pedal top, palm centre to grip axis, paw skin gap to the rubber.
# 3. speed: per bone, world turn per frame relative to the bike; peak per group (arms, legs, spine/head) and the peak
#    2nd difference |w_f - w_(f-1)| (one-frame spike), deg / frame.
# 4. bone lengths, knee / elbow flips (bend-direction change per frame), loop closure (frame 0 vs last).
# Contact flags (holding / on the pedal / seated) come from HARE's joints (as s19); pass hare's out.json for the cat.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'mtb-ready'))
import numpy as np
from ridelib import *
from surf import Body, Bike, Meter, xf, odd_inside, PARTS
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; glb, pts, outp = a[0], a[1], a[2]; ref = json.load(open(a[3])) if len(a) > 3 else None
ONLY = os.environ.get('ONLY'); DENSE = int(os.environ.get('DENSE', 1))
R = Ride(glb, pts); R.attach(); g = R.g
bn = [i for i, n in enumerate(g.j['nodes']) if n.get('skin') is not None][0]; nd = g.j['nodes'][bn]
pr = g.j['meshes'][nd['mesh']]['primitives'][0]; sk = g.j['skins'][nd['skin']]
order = [g.names[i][len(P):] for i in sk['joints']]
ib = g.acc(sk['inverseBindMatrices']); IBM = {order[k]: ib[k].reshape(4, 4).T for k in range(len(order))}
body = Body(g.acc(pr['attributes']['POSITION']), g.acc(pr['attributes']['JOINTS_0']), g.acc(pr['attributes']['WEIGHTS_0']),
            g.acc(pr['indices']).ravel(), order, ibm=IBM)
bike = Bike(g, R.pts); MT = Meter(body, bike); MT.seat_rail = True   # pass 3: a seat reading through the saddle shell onto the rails below is not the seat
W0 = R.worlds(None, 0); MT.setup_frame(W0)
Bn0, Bi0, S0 = bike.frame_of(W0)
hp, hj, hw = hare_mesh(g); off, _ = sit_offset_w(hp, hj, hw, W0[P + 'Hips'])
STANDING = {'ready', 'pump', 'tuck'}
LOOP = {'stand', 'pedal', 'tuck', 'pump', 'air', 'idle_start', 'ready'}
LEGB = ('UpLeg', 'Leg', 'Foot', 'ToeBase')

# grip rubber extent along its axis (fork_bars verts at the rubber radius), bike metric frame at rest
Vf0 = bike.part(W0, 'fork_bars', Bi0)[0]; GEXT = {}
for sd in 'LR':
    c, ax, r, gp = MT.grip[sd]; d = Vf0 - c; al = d @ ax; rad = np.linalg.norm(d - np.outer(al, ax), axis=1)
    on = (np.abs(rad - r) < 0.004) & (np.abs(al) < 0.08); GEXT[sd] = (float(al[on].min()), float(al[on].max()))

# frame vertex normals (part local) -> saddle-top vertices
fv, ft = bike.parts['frame']
fn = np.zeros_like(fv)
for t in ft:
    n_ = np.cross(fv[t[1]] - fv[t[0]], fv[t[2]] - fv[t[0]])
    for k in t: fn[k] += n_
fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)


def dense_pts(v, t, step=0.01):
    """points on the triangles, about step apart (part local units)."""
    out = [v]
    for tri in t:
        A, B, C = v[tri[0]], v[tri[1]], v[tri[2]]
        L = max(np.linalg.norm(B - A), np.linalg.norm(C - B), np.linalg.norm(A - C)); n = int(math.ceil(L / step))
        if n <= 1: out.append(((A + B + C) / 3)[None]); continue
        for i in range(n + 1):
            for j in range(n + 1 - i):
                if (i, j) in ((0, 0), (n, 0), (0, n)): continue
                out.append((A + (B - A) * (i / n) + (C - A) * (j / n))[None])
    return np.concatenate(out)


DP = {p: dense_pts(*bike.parts[p], step=0.01 / S0) for p in PARTS} if DENSE else {}


def grip_class(sd, pb):
    """is a bike point (metric frame) on the grip rubber of side sd."""
    c, ax, r, gp = MT.grip[sd]; d = pb - c; al = d @ ax; rad = np.linalg.norm(d - al * ax)
    a0, a1 = GEXT[sd]
    if (a0 - 0.006 < al < a1 + 0.006) and abs(rad - r) < 0.006: return True
    return (a0 - 0.004 < al < a1 + 0.004) and rad < r + 0.006   # the grip's end caps (inside the fist too)


def saddle_top(pb, tree, how):
    """is pb (metric frame) at the saddle top: a ray down from above the saddle at pb's (x, z) meets the frame first
    within 3 mm of a bike point / above a body vertex by at most 15 mm."""
    x0, x1, z0, z1, top = MT.sbox
    if not (x0 - 0.003 < pb[0] < x1 + 0.003 and z0 - 0.003 < pb[2] < z1 + 0.003): return False
    h = tree.ray_cast(Vector((pb[0], top + 0.05, pb[2])), Vector((0, -1, 0)), 0.2)
    if h[0] is None: return False
    return abs(h[0].y - pb[1]) < 0.003 if how == 'bike_in_body' else -0.001 < h[0].y - pb[1] < 0.015


def classify(p, how, bone, pb, fl, nrm=None, tree=None):
    """class of one overlap. pb: the bike point / body vertex (metric frame); tree: the frame's BVH (metric frame)."""
    sd = 'L' if bone.startswith('Left') else 'R' if bone.startswith('Right') else ''
    if p == 'fork_bars' and 'Hand' in bone and fl.get('hand' + sd):
        if how == 'bike_in_body' and grip_class(sd, pb): return 'wrap'
        if how == 'body_in_bike' and grip_class(sd, pb): return 'grip'
    if p == 'pedal_' + sd and ('Foot' in bone or 'Toe' in bone) and fl.get('foot' + sd): return 'sole'
    if p == 'frame' and bone in ('Hips', 'LeftUpLeg', 'RightUpLeg') and fl.get('seat'):
        if tree is not None and saddle_top(pb, tree, how): return 'seattop'
    return 'body'


def inside(V, W, fl, dense=False):
    """list of (class, depth, part, how, bone). V: skinned body, world."""
    Bn, Bi, s = bike.frame_of(W); V = xf(Bi, V)
    tb =BVHTree.FromPolygons([Vector(x) for x in V], body.tris); out = []
    lo = V.min(axis=0) - 0.01; hi = V.max(axis=0) + 0.01
    for p in PARTS:
        Vp, Tp, tp, Mp = bike.part(W, p, Bi)
        src = xf(Mp, DP[p]) if dense else Vp
        for i in np.where(np.all((src > lo) & (src < hi), axis=1))[0]:
            loc, nor, fi, dist = tb.find_nearest(Vector(src[i]), 0.08)
            if loc is None or dist <= 0.0005 or (Vector(src[i]) - loc).dot(nor) >= 0: continue
            if not odd_inside(tb, src[i]): continue
            tri = body.tris[fi]; bone = body.dom[tri[int(np.argmin([np.linalg.norm(V[k] - src[i]) for k in tri]))]]
            out.append((classify(p, 'bike_in_body', bone, src[i], fl, tree=tp if p == 'frame' else None), dist, p, 'bike_in_body', bone))
        if dense: continue
        plo = Vp.min(axis=0) - 0.005; phi = Vp.max(axis=0) + 0.005
        for i in np.where(np.all((V > plo) & (V < phi), axis=1))[0]:
            loc, nor, fi, dist = tp.find_nearest(Vector(V[i]), 0.08)
            if loc is None or dist <= 0.0005 or (Vector(V[i]) - loc).dot(nor) >= 0: continue
            if not odd_inside(tp, V[i]): continue
            out.append((classify(p, 'body_in_bike', body.dom[i], V[i], fl, tree=tp if p == 'frame' else None), dist, p, 'body_in_bike', body.dom[i]))
    return out


THR_R = float(os.environ.get('THR_R', 0.02))
def threaded(V, W, sd):
    """pass 3: is the closed paw threaded on its bar (the grip axis runs through it: paw centre within THR_R of the axis,
    between the bar's inner end of the rubber - 5 cm and its outer end + 7.5 cm). While threaded the bar inside it is
    the grip inside a closed hand (sliding on / off the bar end), counted like holding. -> (bool, radial, axial)"""
    Bn, Bi, s = bike.frame_of(W); c, ax, r, gp = MT.grip[sd]; a0, a1 = GEXT[sd]
    m = (body.cls == 'hand') & (body.side == sd); pc = xf(Bi, V[m]).mean(axis=0) - c; al = float(pc @ ax)
    rad = float(np.linalg.norm(pc - al * ax))
    return (rad <= THR_R and a0 - 0.05 < al < a1 + 0.075), rad, al


def grip_skin(V, W, sd):
    """paw skin vs the grip rubber: (deepest skin inside the rubber, closest skin gap to the rubber) over the grip length."""
    Bn, Bi, s = bike.frame_of(W); c, ax, r, gp = MT.grip[sd]; a0, a1 = GEXT[sd]
    m = (body.cls == 'hand') & (body.side == sd); Vb = xf(Bi, V[m]); d = Vb - c; al = d @ ax
    rad = np.linalg.norm(d - np.outer(al, ax), axis=1); k = (al > a0) & (al < a1)
    if not k.any(): return None, None
    return float(max(0.0, (r - rad[k]).max())), float(max(0.0, (rad[k] - r).min()))


GROUPS = {'arms': [s + b for s in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand')],
          'legs': [s + b for s in ('Left', 'Right') for b in LEGB],
          'spine': ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']}
LIMBS = [b for v in GROUPS.values() for b in v]
SEGS = [(s + a, s + b) for s in ('Left', 'Right') for a, b in (('UpLeg', 'Leg'), ('Leg', 'Foot'), ('Foot', 'ToeBase'), ('Arm', 'ForeArm'), ('ForeArm', 'Hand'))]
HINGE = [(s + a, s + b, s + c) for s in ('Left', 'Right') for a, b, c in (('UpLeg', 'Leg', 'Foot'), ('Arm', 'ForeArm', 'Hand'))]
rest_len = {(a_, b_): (W0[P + a_].translation - W0[P + b_].translation).length for a_, b_ in SEGS}


def rotvec(q):
    q = q.normalized()
    if q.w < 0: q = -q
    ang = 2 * math.acos(min(1.0, q.w)); s_ = math.sqrt(max(1 - q.w * q.w, 0))
    return np.zeros(3) if s_ < 1e-9 else np.array([q.x, q.y, q.z]) / s_ * math.degrees(ang)


rep = {'file': os.path.basename(glb), 'clips': {}}
for clip in R.clips:
    if ONLY and clip not in ONLY.split(','): continue
    n = int(round(R.dur[clip] * 30)) + 1; rows = []; Q = []; JP = []
    for k in range(n):
        t = min(k / 30.0, R.dur[clip]); W = R.worlds(clip, t)
        V = body.skin({j: W[P + j] for j in order})
        m = MT.measure(V, W, want=('seat', 'hand', 'foot'))
        if ref is None:
            fl = {}
            for s_, gk, pk in (('L', 'gripL', 'pedL'), ('R', 'gripR', 'pedR')):
                S_ = 'Left' if s_ == 'L' else 'Right'
                palm = (W[P + S_ + 'Hand'].translation + W[P + S_ + 'HandMiddle1'].translation) * 0.5
                fl['hand' + s_] = (palm - R.point(W, gk)).length <= 0.03
                fl['foot' + s_] = (W[P + S_ + 'ToeBase'].translation - R.point(W, pk)).length <= 0.065
            Bn, Bi, s = bike.frame_of(W); sbm = xf(Bi, np.array([list(W[P + 'Hips'] @ off)]))[0]
            x0, x1, z0, z1, top = MT.sbox
            fl['seat'] = clip not in STANDING and x0 < sbm[0] < x1 and (z0 - 0.02) < sbm[2] < (z1 + 0.02) and sbm[1] - top < 0.04
        else:
            fl = ref['clips'][clip]['rows'][k]['contact']
        th_ = {sd: threaded(V, W, sd) for sd in 'LR'}; fl2 = dict(fl)
        for sd in 'LR': fl2['hand' + sd] = bool(fl.get('hand' + sd)) or th_[sd][0]
        ins = inside(V, W, fl2)
        best = {}
        for c_, d_, p_, h_, b_ in ins:
            if d_ > best.get(c_, (0,))[0]: best[c_] = (round(d_, 4), p_, h_, b_)
        if DENSE:
            for c_, d_, p_, h_, b_ in inside(V, W, fl2, dense=True):
                c_ = 'dense_' + c_
                if d_ > best.get(c_, (0,))[0]: best[c_] = (round(d_, 4), p_, h_, b_)
        gs = {sd: grip_skin(V, W, sd) for sd in 'LR'}
        Bq = W['mtb_bike'].to_quaternion().inverted(); Bm = W['mtb_bike'].inverted()
        Q.append({b: Bq @ W[P + b].to_quaternion() for b in LIMBS})
        JP.append({j: (bike.frame_of(W)[0].inverted() @ W[P + j].translation) for j in set(x for h in HINGE for x in h)})
        seglen = max(abs((W[P + a_].translation - W[P + b_].translation).length - rest_len[(a_, b_)]) for a_, b_ in SEGS)
        rows.append({'f': k, 'contact': fl, 'seat': m['seat'], 'handL': m['handL'], 'handR': m['handR'], 'footL': m['footL'],
                     'footR': m['footR'], 'grip_inL': gs['L'][0], 'grip_gapL': gs['L'][1], 'grip_inR': gs['R'][0],
                     'grip_gapR': gs['R'][1], 'ins': best, 'seglen': seglen,
                     'thr': {sd: [th_[sd][0] and not fl.get('hand' + sd), round(th_[sd][1], 4), round(th_[sd][2], 4)] for sd in 'LR'}})
    # speed + one-frame spikes per bone, peak per group
    sp = {}; sp2 = {}
    for b in LIMBS:
        w = [None] + [rotvec(Q[f][b] @ Q[f - 1][b].inverted()) for f in range(1, n)]
        sp[b] = [float(np.linalg.norm(x)) for x in w[1:]]
        sp2[b] = [float(np.linalg.norm(w[f] - w[f - 1])) for f in range(2, n)]
        if clip in LOOP and n > 2: sp2[b].append(float(np.linalg.norm(w[1] - w[-1])))
    speed = {}
    for gname, bl in GROUPS.items():
        pk = max(((max(sp[b]) if sp[b] else 0.0, b, int(np.argmax(sp[b])) + 1 if sp[b] else 0) for b in bl))
        p2 = max(((max(sp2[b]) if sp2[b] else 0.0, b, int(np.argmax(sp2[b])) + 2 if sp2[b] else 0) for b in bl))
        speed[gname] = {'peak': round(pk[0], 2), 'bone': pk[1], 'f': pk[2], 'spike': round(p2[0], 2), 'spike_bone': p2[1], 'spike_f': p2[2]}
    # knee / elbow bend direction change per frame (bike frame), bend > 15 deg
    flip = 0.0; flip_at = None; prev = {}
    for f in range(n):
        for a_, b_, c_ in HINGE:
            A, B, C = JP[f][a_], JP[f][b_], JP[f][c_]
            u = (C - A).normalized(); kd = (B - A) - u * (B - A).dot(u)
            bend = math.degrees((B - A).angle(C - B)) if (B - A).length and (C - B).length else 0
            if bend > 15 and kd.length > 1e-5:
                kd.normalize()
                if b_ in prev and prev[b_] is not None:
                    dv = math.degrees(prev[b_].angle(kd))
                    if dv > flip: flip, flip_at = dv, (f, b_)
                prev[b_] = kd
            else: prev[b_] = None
    loopd = None
    if clip in LOOP:
        loopd = max(math.degrees(Q[0][b].rotation_difference(Q[-1][b]).angle) for b in LIMBS)
        loopd = min(loopd, 360 - loopd)
    # worst per clip
    def cf(key): return [r for r in rows if r['contact'].get(key)]
    w = {}
    seat = [r['seat'] for r in cf('seat') if r['seat'] is not None]
    w['seat_gap'] = max([max(0, x) for x in seat]) if seat else None
    w['seat_sink'] = max([max(0, -x) for x in seat]) if seat else None
    w['hand'] = max([r['hand' + s_] for s_ in 'LR' for r in cf('hand' + s_)] or [None]) if any(cf('handL') + cf('handR')) else None
    gi = [r['grip_in' + s_] for s_ in 'LR' for r in cf('hand' + s_) if r['grip_in' + s_] is not None]
    gg = [r['grip_gap' + s_] for s_ in 'LR' for r in cf('hand' + s_) if r['grip_gap' + s_] is not None]
    w['grip_in'] = max(gi) if gi else None; w['grip_gap'] = max(gg) if gg else None
    fv_ = [r['foot' + s_] for s_ in 'LR' for r in cf('foot' + s_) if r['foot' + s_] is not None]
    w['foot_gap'] = max([max(0, x) for x in fv_]) if fv_ else None
    w['foot_sink'] = max([max(0, -x) for x in fv_]) if fv_ else None
    ins = {}
    for r in rows:
        for c_, v in r['ins'].items():
            if v[0] > ins.get(c_, (0,))[0]: ins[c_] = (v[0], r['f'], v[1], v[2], v[3])
    w['inside'] = ins
    w['seglen'] = max(r['seglen'] for r in rows); w['flip'] = (round(flip, 1), flip_at); w['loop'] = loopd
    w['speed'] = speed
    rep['clips'][clip] = {'worst': w, 'rows': rows, 'sp': {b: [round(x, 2) for x in sp[b]] for b in LIMBS}}
    fm = lambda x: None if x is None else round(x * 1000, 1)
    print('QA', clip, 'n', n, '| body', {c_: (fm(v[0]), v[1], v[2], v[4]) for c_, v in ins.items() if c_ != 'wrap'},
          '| seat', fm(w['seat_gap']), fm(w['seat_sink']), '| sole', fm(w['foot_gap']), fm(w['foot_sink']), '| palm', fm(w['hand']),
          'grip in/gap', fm(w['grip_in']), fm(w['grip_gap']), '| speed', {k_: (v['peak'], v['spike']) for k_, v in speed.items()},
          '| flip', w['flip'], 'loop', loopd and round(loopd, 2), 'seg', round(w['seglen'] * 1000, 2), flush=True)
json.dump(rep, open(outp, 'w'), default=lambda o: float(o) if isinstance(o, (np.floating,)) else bool(o) if isinstance(o, np.bool_) else list(o) if isinstance(o, (Vector, np.ndarray)) else str(o))
print('QA_DONE')
